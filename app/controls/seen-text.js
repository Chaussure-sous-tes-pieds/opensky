// Reads the words under a click from the picture, for desktops that don't name
// their buttons. Only used to ask one more question. It stays on this computer.
const { readWords } = require("../pointing");

const area = { width: 520, height: 72 };

// The run of words the point is in. A wide gap starts another button.
function wordsAt(words, at) {
  let run = [],
    best = null;
  const end = () => {
    if (!run.length) return;
    const top = Math.min(...run.map((w) => w.rect.top)),
      bottom = Math.max(...run.map((w) => w.rect.bottom)),
      left = run[0].rect.left,
      right = run.at(-1).rect.right,
      high = bottom - top;
    const dx = Math.max(left - at.x, at.x - right, 0),
      dy = Math.max(top - at.y, at.y - bottom, 0);
    // A button is a bit larger than its words.
    if (dx <= high * 3 && dy <= high && (!best || dx + dy < best.far))
      best = { far: dx + dy, text: run.map((w) => w.text).join(" ") };
    run = [];
  };
  for (const word of words) {
    const last = run.at(-1)?.rect;
    if (last && word.rect.left - last.right > (last.bottom - last.top) * 1.5)
      end();
    if (word.text.trim()) run.push(word);
    if (word.flags & 2) end();
  }
  end();
  return best?.text.trim() ?? "";
}

// The reader only sees light words on a darker button, so turn the picture
// around once for the others.
function inverted(image) {
  const { nativeImage } = require("electron");
  const pixels = image.toBitmap();
  for (let i = 0; i < pixels.length; i++)
    if (i % 4 !== 3) pixels[i] = 255 - pixels[i];
  return nativeImage.createFromBitmap(pixels, image.getSize());
}

// Null when the words couldn't be read, which isn't the same as no words.
async function textAt(frame, { x, y }, signal, read = readWords) {
  const { nativeImage } = require("electron");
  const image = nativeImage.createFromDataURL(frame);
  const { width, height } = image.getSize();
  if (!width || !height) return null;
  const w = Math.min(area.width, width),
    h = Math.min(area.height, height);
  const px = (x * width) / 1000,
    py = (y * height) / 1000;
  const left = Math.round(Math.min(Math.max(px - w / 2, 0), width - w)),
    top = Math.round(Math.min(Math.max(py - h / 2, 0), height - h));
  const crop = image.crop({ x: left, y: top, width: w, height: h });
  const names = [];
  for (const part of [crop, inverted(crop)]) {
    const url = part.resize({ width: w * 2, height: h * 2 }).toDataURL();
    // The reader may still be starting the first time.
    const found = (await read(url, signal)) ?? (await read(url, signal));
    if (!found) return null;
    const at = { x: (px - left) * 2, y: (py - top) * 2 };
    const name = wordsAt(found.words, at);
    if (name) names.push(name);
  }
  return names;
}
module.exports = { textAt, wordsAt };
