const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { installed } = require("../app/linux-apps");
const { repair, validate } = require("../app/commands");
const { chord } = require("../app/linux");

test("only visible menu entries can be started", () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "sky-apps-"));
  fs.mkdirSync(path.join(dir, "applications"));
  const put = (name, text) =>
    fs.writeFileSync(path.join(dir, "applications", name), text);
  put(
    "org.a.Edit.desktop",
    "[Desktop Entry]\nType=Application\nName=Éditeur X\nExec=x\n[Desktop Action n]\nName=Autre\n",
  );
  put(
    "hidden.desktop",
    "[Desktop Entry]\nType=Application\nName=Caché\nExec=x\nNoDisplay=true\n",
  );
  const found = installed({ XDG_DATA_HOME: dir, XDG_DATA_DIRS: "/nowhere" });
  assert(found.has("editeur x") && found.has("edit"));
  assert(!found.has("cache") && !found.has("autre") && !found.has("../x"));
  fs.rmSync(dir, { recursive: true });
});
test("near misses are repaired, wrong calls still fail", () => {
  assert.deepEqual(
    validate(repair('[{"action":"press","key":"F2"}]'))[0].text,
    "f2",
  );
  assert.equal(validate(repair([{ action: "click", x: "5", y: 6 }]))[0].x, 5);
  const [click, type] = validate(
    repair(
      '[{"action": "click", "x": 5, y": 6}, {"action":"type","text":"a, y\\": 1"}]',
    ),
  );
  assert.deepEqual([click.y, type.text], [6, 'a, y": 1']);
  for (const bad of [
    "x",
    null,
    [{ action: "press" }],
    [{ action: "shell", text: "ls" }],
  ])
    assert.throws(() => validate(repair(bad)));
});
test("Meta alone, a pair of coordinates and a generic editor are understood", () => {
  assert.deepEqual(chord("meta"), { mods: [], key: "Super_L" });
  const [press, click] = validate(
    repair([
      { action: "key", text: "Super" },
      { action: "click", x: [539, 351] },
    ]),
  );
  assert.deepEqual([press.action, press.text], ["press", "meta"]);
  assert.deepEqual([click.x, click.y], [539, 351]);
  for (const bad of ["ctrl", "meta+meta", "metal"])
    assert.throws(() => validate([{ action: "press", text: bad }]));
  // The menu's own name wins, so accept either answer.
  validate(repair([{ action: "open", text: "Text Editor" }]));
});
test("function keys use X11 names", () => {
  assert.deepEqual(chord("alt+f4"), { mods: ["alt"], key: "F4" });
  assert.throws(() => chord("f13"));
});

test("typing compares only the window that Plasma names", async () => {
  const { Guard } = require("../app/controls/guard");
  const bounds = { x: 0, y: 0, width: 1000, height: 1000 };
  let at = { window: "a", frame: { x: 100, y: 100, width: 300, height: 300 } };
  const areas = [];
  const guard = new Guard({
    access: { close() {}, run: async () => null, focus: () => null },
    bounds: () => null,
    read: async () => "now",
    reviewMode: () => "never",
    approve: async () => true,
    delay: async () => {},
    desktopFocus: async () => ({ ...at, bounds }),
    patchMatches: (_a, _b, _s, area) => {
      areas.push(area);
      return !!area;
    },
  });
  const look = async () => {
    guard.reset();
    guard.saw("then", {});
    await guard.observe("then");
  };
  const type = { action: "type", text: "x" };
  await look();
  await guard.before(type, async () => {});
  assert.deepEqual(areas.at(-1), { x: 100, y: 100, w: 300, h: 300 });

  await look();
  await guard.observation.focus;
  at = { ...at, window: "b" };
  await assert.rejects(
    guard.before(type, async () => {}),
    { unsent: true },
  );

  at = { window: "a", frame: { x: 1200, y: 0, width: 300, height: 300 } };
  await look();
  await assert.rejects(
    guard.before(type, async () => {}),
    /target changed/,
  );
});

test("a click on Pay asks even when the AI calls it harmless", () => {
  const { cost } = require("../app/controls/cost");
  const { wordsAt } = require("../app/controls/seen-text");
  const click = { action: "click", effect: "none", x: 5, y: 5 };
  for (const [words, kind] of [
    [["Payer maintenant"], "pay"],
    [["", "Passer la commande"], "pay"],
    [["Rechercher"], null],
    [[], null],
    [undefined, null],
    // Nobody could read it.
    [null, "unknown"],
  ])
    assert.equal(cost(click, { words }), kind);
  const word = (text, left, right, flags = 0) => ({
    text,
    flags,
    rect: { left, right, top: 10, bottom: 30 },
  });
  const row = [
    word("Annuler", 0, 80),
    word("Payer", 200, 260),
    word("12 €", 268, 300, 2),
  ];
  assert.equal(wordsAt(row, { x: 230, y: 20 }), "Payer 12 €");
  assert.equal(wordsAt(row, { x: 40, y: 20 }), "Annuler");
  assert.equal(wordsAt(row, { x: 230, y: 90 }), "");
});
test("Enter runs a command in Konsole, and Delete removes files in Dolphin", () => {
  const { cost } = require("../app/controls/cost");
  const press = (text, id) =>
    cost(
      { action: "press", effect: "none", text },
      { app: { id }, platform: "linux" },
    );
  assert.equal(press("enter", "org.kde.konsole"), "run");
  assert.equal(press("enter", "org.kde.plasmashell"), "run");
  assert.equal(press("enter", "org.kde.krunner"), "run");
  assert.equal(press("meta", "firefox"), null);
  assert.equal(press("enter", "firefox"), null);
  assert.equal(press("delete", "org.kde.dolphin"), "delete");
  assert.equal(press("delete", "org.kde.kwrite"), null);
});

test("an empty reply is asked again, and steps inside reasoning never run", async () => {
  const { CustomGateway } = require("../app/vercel");
  const answers = [
    { content: "", reasoning_content: '<tool_call>[{"action":"click"}]' },
    { content: "It is Friday." },
  ];
  const sent = [];
  const run = async (replies) => {
    const events = [];
    await new CustomGateway(
      "sample",
      {
        baseUrl: "http://127.0.0.1:9/v1",
        model: "vision",
        preferences: "",
        arm() {},
        cancel() {},
        status() {},
        frame: async () => "image",
        act: assert.fail,
        done: (text) => events.push(text),
        error: (text) => events.push({ error: text }),
      },
      async (_, init) => {
        sent.push(JSON.parse(init.body));
        return Response.json({ choices: [{ message: replies.shift() }] });
      },
    ).ask("What day does the calendar on screen show?");
    return events;
  };
  assert.deepEqual(await run(answers), ["It is Friday."]);
  assert.equal(sent.length, 2);
  const empty = () => ({ content: "" });
  assert.deepEqual(await run([empty(), empty(), empty(), empty(), empty()]), [
    { error: "No answer from this model." },
  ]);
  assert.equal(sent.length, 6);
});
