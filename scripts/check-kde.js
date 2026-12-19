// Run the real app on KDE Plasma (Wayland) without taking the keyboard focus:
// it starts as a login launch, so the bar stays hidden, and only draws a label.
// It makes no model calls. Pass a saved portal token file to skip the dialog.
const { app, BrowserWindow } = require("electron");
const { setTimeout: wait } = require("node:timers/promises");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { isGnomeWayland } = require("../app/gnome");

const fail = (error) => {
  console.error(error);
  app.exit(1);
};
process.on("uncaughtException", fail);
process.on("unhandledRejection", fail);
if (!isGnomeWayland(process.env) || !process.argv.includes("--login"))
  fail(Error("Run this in a Plasma session on Wayland, with --login."));
const dir = fs.mkdtempSync(path.join(os.tmpdir(), "opensky-kde-"));
app.setPath("userData", dir);
const token = process.env.OPENSKY_TOKEN_FILE;
if (token) fs.copyFileSync(token, path.join(dir, "gnome-session"));
process.on("exit", () => fs.rmSync(dir, { recursive: true, force: true }));
setTimeout(() => fail(Error("KDE check timed out.")), 60000).unref();
require("../app/codex").Server = class {
  async account() {
    return false;
  }
  close() {}
};

async function until(check, what, limit = 2000) {
  const started = performance.now();
  while (!(await check())) {
    if (performance.now() - started > limit) throw Error("Expected " + what);
    await wait(20);
  }
  return Math.round(performance.now() - started);
}

require("../app/main");
app.whenReady().then(async () => {
  let bar;
  await until(
    () =>
      (bar = BrowserWindow.getAllWindows().find((w) =>
        w.webContents.getURL().endsWith("bar.html"),
      )) && !bar.webContents.isLoading(),
    "the command bar",
    10000,
  );
  const run = (code) => bar.webContents.executeJavaScript(code);
  const answer = () => run('document.getElementById("answer").textContent');
  console.log("bar visible:", bar.isVisible(), "focused:", bar.isFocused());
  for (const round of ["first", "restored"]) {
    const ms = performance.now();
    await run('sky.send("command", "label Hello")');
    await until(async () => (await answer()) === "Done", "a label", 30000);
    console.log(
      "label in the",
      round,
      "session:",
      Math.round(performance.now() - ms),
      "ms",
    );
    await run('sky.send("stop")');
    await wait(500);
  }
  console.log("bar focused at the end:", bar.isFocused());
  app.quit();
});
