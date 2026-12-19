// Installed applications, from their desktop entries. Only an entry that is
// already in the menu can be started, never a command, path or argument.
const fs = require("node:fs");
const path = require("node:path");
const { homedir } = require("node:os");

const plain = (text) =>
  text
    .normalize("NFD")
    .replace(/\p{M}/gu, "")
    .toLowerCase()
    .replace(/\s+/g, " ")
    .trim();

function folders(env) {
  const own =
    env.XDG_DATA_HOME || path.join(env.HOME || homedir(), ".local/share");
  const shared = env.XDG_DATA_DIRS || "/usr/local/share:/usr/share";
  return [own, ...shared.split(":")]
    .filter(Boolean)
    .map((dir) => path.join(dir, "applications"));
}

function parse(text) {
  const entry = {};
  let inside = false;
  for (const line of text.split("\n")) {
    if (line.startsWith("[")) inside = line.trim() === "[Desktop Entry]";
    else if (inside) {
      const at = line.indexOf("=");
      if (at > 0) entry[line.slice(0, at).trim()] ??= line.slice(at + 1).trim();
    }
  }
  return entry;
}

function installed(env = process.env) {
  const language = (env.LC_MESSAGES || env.LANG || "").slice(0, 2);
  const seen = new Set();
  const found = new Map();
  for (const dir of folders(env)) {
    let files;
    try {
      files = fs.readdirSync(dir, { recursive: true });
    } catch {
      continue;
    }
    for (const file of files) {
      if (!file.endsWith(".desktop")) continue;
      // The first folder wins, so people can hide or replace an entry.
      const id = file.replaceAll("/", "-");
      if (seen.has(id)) continue;
      seen.add(id);
      let entry;
      try {
        entry = parse(fs.readFileSync(path.join(dir, file), "utf8"));
      } catch {
        continue;
      }
      if (
        entry.Type !== "Application" ||
        !entry.Exec ||
        entry.NoDisplay === "true" ||
        entry.Hidden === "true"
      )
        continue;
      const app = { id, file: path.join(dir, file), name: entry.Name || id };
      const short = id.replace(/\.desktop$/, "");
      for (const name of [
        entry.Name,
        entry["Name[" + language + "]"],
        short,
        short.split(".").at(-1),
      ])
        if (name && !found.has(plain(name))) found.set(plain(name), app);
    }
  }
  return found;
}

let cache,
  at = 0;
function apps(env = process.env) {
  if (!cache || Date.now() - at > 60000) {
    cache = installed(env);
    at = Date.now();
  }
  return cache;
}
const find = (name, env) => apps(env).get(plain(name));

module.exports = { apps, find, installed, plain };
