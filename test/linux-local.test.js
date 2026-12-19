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
  for (const bad of [
    "x",
    null,
    [{ action: "press" }],
    [{ action: "shell", text: "ls" }],
  ])
    assert.throws(() => validate(repair(bad)));
});
test("function keys use X11 names", () => {
  assert.deepEqual(chord("alt+f4"), { mods: ["alt"], key: "F4" });
  assert.throws(() => chord("f13"));
});
