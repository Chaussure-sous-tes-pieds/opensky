const { setTimeout: wait } = require("node:timers/promises");
const { controlMap, hints, hit, pointTarget, findLabel } = require("./map");
const { cost, needsHand } = require("./cost");

const uncertain =
  "No visible change. Inspect the next image. Do not repeat this input or assume it worked.";
const uncertainClick =
  "No visible change near the click. Inspect the new image for effects elsewhere. Do not repeat the click or assume it worked.";
const elsewhere =
  "Something else may have the keyboard now. Inspect the new image before continuing.";
const changed =
  "The screen changed. Check the result in the new image before continuing.";
const safeKey =
  /^(?:tab|shift\+tab|escape|left|right|up|down|home|end|pageup|pagedown|primary\+[lfta=\-1-9]|ctrl\+(?:shift\+)?tab)$/i;

// A model cannot grant itself permission with a "confirmed" flag or a reply.
// Unknown targets get the same review as explicitly sensitive ones.
function centerButton(step, item) {
  return (
    step.action === "click" &&
    item?.role === "button" &&
    Math.abs(step.x - item.x) <= 1 &&
    Math.abs(step.y - item.y) <= 1
  );
}
function needsReview(step) {
  // A control's name comes from the active app and cannot establish intent.
  if (step.action.includes("click")) return true;
  if (step.action === "press") return !safeKey.test(step.text);
  return ["record", "copy_region", "type"].includes(step.action);
}
const mutates = (s) =>
  s.action.includes("click") ||
  ["type", "press", "scroll", "open"].includes(s.action);
function signature({ action, x, y, dy, text }, item) {
  if (action.includes("click")) {
    if (!item) {
      return Number.isFinite(x) && Number.isFinite(y)
        ? { action, x, y }
        : JSON.stringify([action]);
    }
    return JSON.stringify([action, item.target.window, item.target.control.id]);
  }
  if (action === "scroll") return JSON.stringify([action, dy]);
  return JSON.stringify([action, text]);
}
function repeats(attempt, retry) {
  if (!retry || typeof retry !== "object" || typeof attempt !== "object")
    return attempt === retry;
  return (
    attempt.action === retry.action &&
    Math.abs(attempt.x - retry.x) < 5 &&
    Math.abs(attempt.y - retry.y) < 5
  );
}
const asClick = ({ x, y }) => ({ action: "click", x, y });
// Thrown before the input goes out, so a fresh look at the screen is enough.
// `detail` is for the AI.
const unsent = (message, detail = "") => {
  throw Object.assign(Error(message), { unsent: true, detail });
};
const stale = (detail) =>
  unsent("Paused · The target changed. Ask again.", detail);

// An answer this late may be about a control that wasn't chosen yet when the
// picture was taken.
const late = 400;
const everything = { x: 0, y: 0, w: 1000, h: 1000 };
// Where a control or window is, in thousandths of the screen like a step.
const place = (box, bounds) =>
  box && {
    x: ((box.x - bounds.x) * 1000) / bounds.width,
    y: ((box.y - bounds.y) * 1000) / bounds.height,
    w: (box.width * 1000) / bounds.width,
    h: (box.height * 1000) / bounds.height,
  };
// Less than a thousandth is rounding.
const still = (a, b) =>
  !!a && !!b && ["x", "y", "w", "h"].every((k) => Math.abs(a[k] - b[k]) < 1);
// The part of `a` that can be seen inside `b`.
function overlap(a, b) {
  if (!a || !b) return null;
  const x = Math.max(a.x, b.x, 0),
    y = Math.max(a.y, b.y, 0);
  const w = Math.min(a.x + a.w, b.x + b.w, 1000) - x,
    h = Math.min(a.y + a.h, b.y + b.h, 1000) - y;
  return w > 0 && h > 0 ? { x, y, w, h } : null;
}
// What has to look the same before keys are sent: the control that gets them.
// Without one, its whole window. Null means the whole screen, which is also
// the answer when the system couldn't say. False means keys would now go
// somewhere else, so nothing may be sent.
function keyArea(seen, now, touched = false) {
  if (!seen || !now) return null;
  if (seen.window !== now.window) return false;
  if (seen.field && now.field) {
    if (seen.field.id !== now.field.id || !still(seen.field, now.field))
      return false;
    const frame = seen.frame ?? everything;
    const area = overlap(seen.field, frame);
    // A browser can name the whole page for a moment, whichever box has the
    // keys. That says too little, so its window counts. So it does after the
    // person did something: the same box can now belong to another chat.
    // An editor can name only the spot at its cursor, which says too little too.
    const tiny = !!area && (area.w < 10 || area.h < 6);
    if (
      !touched &&
      !tiny &&
      (!area || area.w * area.h <= (frame.w * frame.h) / 2)
    )
      return area;
  }
  if (!seen.frame || !now.frame) return null;
  return still(seen.frame, now.frame) && overlap(seen.frame, everything);
}
// Whether keys clearly go to another window or control than before.
const left = (from, to) =>
  !!from &&
  !!to &&
  (from.window !== to.window ||
    (!!from.field && !!to.field && from.field.id !== to.field.id));
// A spreadsheet edits a cell in a box of its own, right on top of the cell.
const elsewhereNow = (from, to) =>
  left(from, to) &&
  (from.window !== to.window || !overlap(from.field, to.field));
const keys = (step) => step.action === "type" || step.action === "press";

class Guard {
  constructor({
    access,
    bounds,
    read,
    approve,
    patchMatches,
    showLabel,
    delay = wait,
    reviewMode = () => "all",
    front = () => null,
    clicks = () => null,
    strokes = () => null,
    inFront = () => null,
    desktopFocus = null,
    textAt = null,
  }) {
    Object.assign(this, {
      access,
      bounds,
      read,
      approve,
      patchMatches,
      showLabel,
      delay,
      reviewMode,
      front,
      clicks,
      strokes,
      inFront,
      desktopFocus,
      textAt,
    });
    this.reset();
  }
  asks(step, item, kind) {
    // A numbered selection is chosen locally from a badge, so it always gets
    // the preview and one-time approval promised in SECURITY.md.
    if (item?.number != null) return true;
    const mode = this.reviewMode();
    if (mode === "never") return false;
    // Ask when a mistake would pay, send, delete, move or record something.
    if (mode === "matters") return !!kind;
    return true;
  }
  reset(keepAccess = false) {
    this.controller?.abort();
    this.controller = new AbortController();
    // A numbered selection spans two commands and needs the original AX references.
    if (!keepAccess) this.access.close();
    this.observation = this.retry = this.cached = this.attempt = null;
    this.hovered = this.aimed = this.newest = null;
    this.sights = new Map();
    this.unverified = false;
    this.unverifiedClick = false;
    this.lost = this.unseen = this.strayed = false;
    // Words typed for one request must never appear in a question about another.
    this.typed = null;
    this.typedBefore = false;
  }
  get signal() {
    return this.controller.signal;
  }
  // Remember what Opensky typed and in which window, so “Send” can show the
  // exact words. A window that can't be identified leaves them out. So does
  // typing twice, because the last words may be only part of the message.
  wrote(text) {
    const app = this.front();
    const again = this.typedBefore;
    this.typedBefore = true;
    this.typed = null;
    if (!app || again) return;
    if (!this.observation?.map) this.map().catch(() => {});
    this.typed = {
      app: app.id,
      window: this.looked,
      text,
      at: performance.now(),
    };
  }
  // Look again right before the question. The person may have moved to another
  // window of the same app since the last screen was read.
  async written(app, item) {
    const last = this.typed;
    if (!last || !app || last.app !== app.id) return "";
    if (performance.now() - last.at >= 3e5) return "";
    return (await this.inWindow(await last.window, item)) ? last.text : "";
  }
  async inWindow(window, item) {
    if (!window) return false;
    if (item) {
      if (item.target.window !== window) return false;
      const same = await this.access.run("matches", item.target);
      // The helper on Windows was too slow to say. It names windows the same
      // way when it tells where the keys go.
      if (same === "late") return (await this.focused())?.window === window;
      return same === true;
    }
    await this.map();
    return (await this.looked) === window;
  }
  // How often the person has clicked and pressed a key. Null if nobody counts.
  hands() {
    return { clicks: this.clicks() ?? null, strokes: this.strokes() ?? null };
  }
  map() {
    const bounds = this.bounds();
    const snapshot = bounds
      ? this.access.run("snapshot")
      : Promise.resolve(null);
    this.looked = snapshot.then(
      (s) => s?.window || "",
      () => "",
    );
    return snapshot.then((s) => (bounds ? controlMap(s, bounds) : []));
  }
  // Who would get a key now. Only an opaque ID and a place, never a name or text.
  async focused() {
    const hands = this.hands();
    const desktop = this.desktopFocus && (await this.desktopFocus());
    if (desktop) {
      const { window, frame, bounds } = desktop;
      return { window, ...hands, frame: place(frame, bounds), field: null };
    }
    const bounds = this.access.focus && this.bounds();
    const at = bounds && (await this.access.focus());
    if (!at) return null;
    const { window, field } = at;
    return {
      window,
      ...hands,
      frame: place(at.frame, bounds),
      field: field && { id: field.id, ...place(field, bounds) },
    };
  }
  // The same, for a picture that was just taken.
  async focusedIn(hands = this.hands()) {
    const asked = performance.now();
    const ask = () => this.focused().catch(() => null);
    let at = await ask();
    // A browser can name only its window the first time somebody asks. Another
    // window by then says nothing about this picture.
    for (let i = 0; i < 2 && at && !at.field; i++) {
      await this.delay(80);
      const again = await ask();
      // What the person did since the first answer still counts.
      if (again?.window === at.window)
        at = { ...again, clicks: at.clicks, strokes: at.strokes };
    }
    if (!at || performance.now() - asked <= late) return at;
    // It still counts if the person did nothing meanwhile.
    const now = this.hands();
    if (
      ["clicks", "strokes"].some((k) => now[k] == null || now[k] !== hands[k])
    )
      at.field = null;
    return at;
  }
  // Call this with each picture as soon as it's taken for a request. A model can
  // act on it seconds later, and by then somebody may have chosen another box.
  // Without an answer from that moment, the whole screen has to look the same.
  // `hands` is how often the person had clicked and pressed a key just before.
  saw(frame, hands) {
    const { sights } = this;
    if (frame) this.newest = frame;
    if (!frame || !this.access.focus || sights.has(frame)) return;
    const focus = this.focusedIn(hands).then((at) => {
      if (!at && sights.get(frame) === focus) sights.delete(frame);
      if (at) Object.assign(at, hands);
      return at;
    });
    sights.set(frame, focus);
    if (sights.size > 3) sights.delete(sights.keys().next().value);
  }
  // Bind the review to the exact control shown, even when several have
  // the same name. Never replace it with a new snapshot at this position.
  async select(item) {
    const { signal } = this;
    if ((await this.access.run("matches", item.target)) !== true) stale();
    signal.throwIfAborted();
    const frame = await this.read();
    signal.throwIfAborted();
    if (!frame || hit([item], item.x, item.y) !== item) stale();
    this.observation = { frame, map: [item] };
  }
  async point(text, language) {
    const target = pointTarget(text, language);
    if (!target) return false;
    const { signal } = this;
    const item = findLabel(await this.map(), target);
    if (
      !item ||
      signal.aborted ||
      (await this.access.run("matches", item.target)) !== true ||
      signal.aborted
    )
      return false;
    this.showLabel({
      action: "label",
      text: target.label,
      x: item.x,
      y: item.y,
    });
    return true;
  }
  // Start a read only for a command, never for idle live video. Without
  // permission to share labels, model inference starts without waiting for it.
  async observe(frame, share = false) {
    if (!frame) {
      this.observation = null;
      this.access.close();
      return "";
    }
    this.hovered = null;
    // The AI sees what became of its last steps, so it can tell how it went.
    if (frame === this.newest) {
      this.strayed = false;
      // It still has to hear about a step that changed nothing.
      if (this.lost) {
        this.lost = false;
        this.unverified = this.unseen;
        this.unverifiedClick &&= this.unseen;
      }
    }
    const current = (this.observation = {
      frame,
      map: this.map(),
      focus: this.sights.get(frame) ?? null,
    });
    if (!share) return "";
    const controls = await current.map;
    return this.observation === current ? hints(controls) : "";
  }
  takeFrame() {
    const cached = this.cached;
    this.cached = null;
    if (!cached || performance.now() - cached.at >= 180) return null;
    return cached;
  }
  async before(step, check, { requireReview = false } = {}) {
    const { signal, observation } = this;
    this.cached = null;
    // What an earlier step knew about the person's clicks is out of date.
    this.aimed = null;
    signal.throwIfAborted();
    if (this.unverified && !observation?.map && mutates(step))
      throw Error("Paused · Waiting for a new screen.");
    // The person clicked after Opensky's last input, and nobody has looked at
    // where the keys would go now.
    if (this.strayed && keys(step))
      throw Error("Paused · Waiting for a new screen.");
    const click = step.action.includes("click");
    const item =
      click && step.x != null && observation
        ? hit(await (observation.map ??= this.map()), step.x, step.y)
        : null;
    signal.throwIfAborted();
    if (mutates(step)) {
      this.attempt = signature(step, item);
      if (repeats(this.attempt, this.retry))
        unsent("Paused · That action had no visible effect.");
    }
    const review = needsReview(step, item);
    if (step.action === "move" && step.x != null && observation) {
      const now = await this.read();
      signal.throwIfAborted();
      return {
        hover: this.patchMatches(observation.frame, now, asClick(step)),
      };
    }
    if (!click && !review) return {};
    await check();
    const frame =
      (click && this.hoverFrame(step)) ||
      (observation?.frame ?? (await this.read()));
    signal.throwIfAborted();
    if (!frame) stale();
    this.aimed = null;
    const seen = keys(step)
      ? await (observation ? observation.focus : this.focusedIn())
      : null;
    signal.throwIfAborted();
    if (!observation && !this.observation)
      this.observation = { frame, map: null, focus: seen };
    // A saved sequence can outlive the connection for which someone
    // reduced model prompts. Always review its sensitive steps.
    const app = review ? this.front() : null;
    // Plasma doesn’t name buttons, so a click on “Pay” that the AI didn’t
    // declare would go unnoticed. Read the words in the picture instead.
    const words =
      review && click && !item && this.textAt && this.reviewMode() !== "never"
        ? await this.textAt(frame, step, signal)
        : undefined;
    signal.throwIfAborted();
    const kind = review ? cost(step, { item, app, words }) : null;
    // Clicking Allow, or pressing its shortcut, is the person's doing too, but
    // it changes nothing else.
    let allowed;
    if (review && (requireReview || this.asks(step, item, kind))) {
      const typed = this.typed;
      const written = await this.written(app, item);
      signal.throwIfAborted();
      const proposal = {
        step,
        item,
        frame,
        signal,
        kind,
        app,
        words: written,
        hand: needsHand(step, kind, item),
      };
      const answer = await this.approve(proposal);
      if (!answer) throw Error("Action cancelled");
      allowed = answer;
      signal.throwIfAborted();
      await this.delay(85);
      signal.throwIfAborted();
      await check(true);
      // The question was about this app. Never answer it in another one.
      if (app && this.front()?.id !== app.id) stale();
      // It also quoted words from one window, so the key must go to that one.
      if (written && !(await this.inWindow(await typed.window, item))) stale();
      signal.throwIfAborted();
    }
    // A target must still look as it did in the proposal after confirmation.
    // This also protects unlabelled controls and apps with no accessibility API.
    // The bar and the question can still be in the first picture after it closed,
    // so look again for a moment. A change that stays still stops the step.
    for (let looks = allowed ? 4 : 1; ;) {
      const now = await this.read();
      signal.throwIfAborted();
      let area = null;
      if (seen) {
        let at = await this.focused();
        // An app that is busy can fail to answer for a moment. Only reading.
        for (let i = 0; i < 2 && !at; i++) {
          await this.delay(50);
          at = await this.focused();
        }
        signal.throwIfAborted();
        // Where nobody counts, such as on Linux, it may have happened.
        const did = (what, own) =>
          at?.[what] == null ||
          seen[what] == null ||
          at[what] - seen[what] > +(allowed === own);
        const touched = did("clicks", "click") || did("strokes", "keys");
        area = keyArea(seen, at, touched);
        if (area === false) stale();
        // Plasma can open a window on a display that isn't shared.
        if (this.desktopFocus && at?.frame && !overlap(at.frame, everything))
          stale(
            "The active window is on a display you can’t see. Click the window you need first.",
          );
        this.aimed = at;
      }
      if (this.patchMatches(frame, now, step, area)) break;
      if (!--looks) stale();
      await this.delay(100);
      signal.throwIfAborted();
      await check();
    }
    await check();
    if (!item) return { frame };
    if (centerButton(step, item)) {
      // Native activation can await a slow app. Preserve takeover while it runs.
      let paused;
      const poll = setInterval(
        () =>
          Promise.resolve()
            .then(() => check())
            .catch((error) => {
              if (!signal.aborted && !paused) {
                paused = error;
                this.access.close();
              }
            }),
        35,
      );
      let ok;
      const hands = this.hands();
      try {
        ok = await this.access.run("press", { ...item.target, check });
      } finally {
        clearInterval(poll);
      }
      if (paused) throw paused;
      signal.throwIfAborted();
      // The button didn't answer in time and nothing was pressed. The pointer
      // clicks it instead, if it still looks the same.
      if (ok === "unsent")
        return { frame, target: item.target, unanswered: true };
      // A timed-out activation may have succeeded. Never send a second click.
      if (!ok)
        throw Error(
          "Paused · Couldn’t confirm this button. No second click was sent.",
        );
      return { pressed: true, hands };
    }
    return { frame, target: item.target };
  }
  // Typing takes a while, and by clicking the person can choose another box, or
  // another chat in the same one. Call this before each part of the text. A page
  // that moves on by itself, such as to the next box of a code, is fine.
  stays() {
    const seen = this.aimed?.clicks ?? this.clicks();
    return () => {
      if (seen != null && this.clicks() !== seen)
        throw Error("Paused · You took control");
    };
  }
  async recheck({ target, frame, unanswered }, step) {
    const { signal } = this;
    const same =
      target &&
      (unanswered ? "late" : await this.access.run("matches", target));
    signal.throwIfAborted();
    if (same === "late") {
      // The helper on Windows was too slow to say, which happens on a slow
      // computer. Then the picture decides, as it does for a control without a
      // name, and the button's window must still be the one with the keyboard.
      const at = await this.focused();
      signal.throwIfAborted();
      if (at?.window !== target.window) stale();
    } else if (target && same !== true) stale();
    const now = await this.read();
    signal.throwIfAborted();
    if (!this.patchMatches(frame, now, step)) stale();
  }
  // A button can light up under the pointer that Opensky itself put there. The
  // spot looked the same right before, so its new look is what a click there
  // compares with. Everywhere else the earlier picture still counts.
  async hover(step, { hover } = {}) {
    if (!hover) return;
    const { signal } = this;
    let frame;
    for (let i = 0; i < 4; i++) {
      const last = frame;
      frame = await this.read();
      signal.throwIfAborted();
      if (last && this.patchMatches(last, frame, asClick(step))) break;
      await this.delay(100);
      signal.throwIfAborted();
    }
    this.hovered = { x: step.x, y: step.y, frame };
  }
  hoverFrame({ x, y }) {
    const at = this.hovered;
    return at && Math.abs(at.x - x) < 5 && Math.abs(at.y - y) < 5
      ? at.frame
      : null;
  }
  // `arrived` means the pointer was on the target when the click went out. Then
  // an unchanged picture doesn't stop what follows, such as typing into the box
  // that was clicked. The same click still can't be sent again.
  // `more` is the step that comes next, if there is one.
  // `hand` tells how often the person had clicked and pressed a key when Opensky
  // sent its input, how many of each that input added, whether keys follow,
  // which window was in front, if the system says so right away, and whether the
  // app was there.
  async after(step, more, { arrived = false, settle = false, hand } = {}) {
    if (!mutates(step)) return "";
    this.newest = null;
    // Any other input can send the words or open another conversation.
    if (!["type", "scroll"].includes(step.action)) this.typed = null;
    const { signal, observation } = this;
    const earlier = this.hoverFrame(step) || observation?.frame;
    this.hovered = null;
    if (!observation) return "";
    let hands;
    const next = async () => {
      signal.throwIfAborted();
      hands = this.hands();
      const frame = await this.read();
      signal.throwIfAborted();
      if (!frame) throw Error("No current screen. Paused.");
      return frame;
    };
    const local =
      step.action.includes("click") &&
      Number.isFinite(step.x) &&
      Number.isFinite(step.y);
    const unchanged = (frame) =>
      frame === earlier || (local && this.patchMatches(earlier, frame, step));
    let frame = await next();
    let same = unchanged(frame);
    if (same) {
      await this.delay(120);
      frame = await next();
      same = unchanged(frame);
    }
    // A click can fade something in, such as the ring around a text box. An app
    // that opens draws itself bit by bit, and a text box completes a word. Let it
    // finish, or the next step takes it for a change made by someone else. The
    // wait is bounded, because a video never stops.
    const opening = step.action === "open";
    const following = more?.action ? more : null;
    // Only the control that gets the next keys matters to them.
    const narrow = following ? keys(following) : step.action === "type";
    // Nothing is compared before a step such as scrolling or an arrow key, and
    // scrolling by itself has nothing to wait for.
    const compared = following
      ? needsReview(following)
      : step.action !== "scroll";
    // With nothing left to do, the AI looks next. A tab can change at once and
    // its page a moment later, so a tiny change isn't the result yet.
    const looking =
      !more && (step.action === "press" || step.action.includes("click"));
    const turned = () => !this.patchMatches(earlier, frame, { action: "wait" });
    let at = null,
      waiting = false;
    if (
      settle &&
      (looking || (local ? arrived || !same : opening || (!same && compared)))
    ) {
      const before = opening ? await observation.focus : null;
      // An app can take seconds to open the first time. What follows is for it,
      // so wait longer, but only while the old window is still in front.
      const behind = () =>
        hand?.window
          ? [null, hand.window].includes(this.inFront() ?? null)
          : !!before && before.window === at?.window;
      const patience = following && !hand?.there ? 3000 : 0;
      // Its window can be in front before anything is drawn in it. Only that
      // part of the screen tells. A clock elsewhere can change any time.
      const blank = () => {
        const area = overlap(at?.frame, everything);
        if (at?.frame && !area) return same;
        return this.patchMatches(earlier, frame, { action: "wait" }, area);
      };
      const [rounds, limit] = opening
        ? [patience ? 45 : 10, 2000]
        : local
          ? [6, 1200]
          : looking
            ? [5, 1000]
            : [4, 800];
      const until = performance.now() + limit;
      at = await this.focused();
      let quiet = 0,
        moved = looking && turned();
      for (let i = 0; i < rounds; i++) {
        await this.delay(100);
        const last = frame,
          from = at;
        [frame, at] = await Promise.all([next(), this.focused()]);
        same &&= unchanged(frame);
        moved ||= looking && turned();
        waiting = opening && !hand?.there && behind();
        const early = opening && patience > 0 && (waiting || blank());
        const area = keyArea(from, at);
        const calm =
          area !== false &&
          !from === !at &&
          (frame === last ||
            (this.patchMatches(
              last,
              frame,
              { action: "wait" },
              narrow ? area : null,
            ) &&
              (!local || this.patchMatches(last, frame, step))));
        quiet = calm ? quiet + 1 : 0;
        const done = looking
          ? moved || i > 2
          : !early && ((!same && !waiting) || i > (opening ? 4 : 1));
        if (done && quiet >= (opening || looking ? 2 : 1)) break;
        if (performance.now() >= until + (early ? patience : 0)) break;
      }
    }
    const sent = same && local && arrived;
    // What follows would go to the wrong place if the old window still has the
    // keys after opening an app, or another box after typing. Look again first.
    // So would they after the person clicked something meanwhile.
    // Keys can also come in another call that the AI made without looking. Only
    // a click says again where they go.
    const again = this.strayed && !step.action.includes("click");
    const did = (what) =>
      hand?.[what] != null && this[what]() - hand[what] > (hand.own[what] ?? 0);
    this.strayed = again || did("clicks") || did("strokes");
    const clicked = this.strayed && !!hand?.keys;
    const lost =
      !!more &&
      (clicked ||
        waiting ||
        (step.action === "type" && elsewhereNow(this.aimed, at)));
    this.lost = lost;
    this.unseen = same && !sent;
    this.unverified = this.unseen || lost;
    this.unverifiedClick = this.unverified && local;
    this.retry = same ? this.attempt : null;
    this.cached = { frame, hands, at: performance.now() };
    // Another complete call can arrive in this same model response.
    // Keep its baseline, but never reuse the previous control identities.
    this.observation = { frame, map: null, focus: at };
    // What was seen before this input no longer counts.
    this.sights.clear();
    if (at) this.sights.set(frame, Promise.resolve(at));
    if (lost && (clicked || !same))
      return elsewhere + " Remaining actions were skipped.";
    if (sent) return uncertainClick;
    return this.unverified
      ? (local ? uncertainClick : uncertain) +
          (more ? " Remaining actions were skipped." : "")
      : changed;
  }
}
module.exports = { Guard, needsReview, mutates };
