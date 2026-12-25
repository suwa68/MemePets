"use strict";
(() => {
const $ = id => document.getElementById(id);
const compare = Boolean($("action"));
const pets = JSON.parse($("pet-list").textContent);
const {width: W, height: H, columns, rows, timing, idleMultiplier, lookCount, lookPreviewMs, neutral} =
  JSON.parse($("animation-spec").textContent);
const states = [...timing, ["look", Array(lookCount).fill(lookPreviewMs)], ["neutral", [0]]];
const idle = timing.findIndex(([name]) => name === "idle");
const jumping = timing.findIndex(([name]) => name === "jumping");
const angle = index => (index * 360 / lookCount) + "°";
const pad = n => String(n).padStart(2, "0");
const clamp = (n, low, high) => Math.min(high, Math.max(low, n));
const sources = [null, null];
const tickets = [0, 0];
const panels = [...document.querySelectorAll("[data-slot]")];
let state = idle, frame = 0, timer, jumps = 0, resumeIdle = false;
let playing = !matchMedia("(prefers-reduced-motion: reduce)").matches;
let focusX = W / 2, focusY = 64;

function cell() {
  const canvas = document.createElement("canvas");
  canvas.width = W;
  canvas.height = H;
  return canvas;
}

// Decode clips into independent cells so both versions follow the same clock.
async function decodeClip(file) {
  if (!window.ImageDecoder) throw Error("For animated WebP, use a browser with ImageDecoder or open a horizontal strip.");
  const decoder = new ImageDecoder({ data: await file.arrayBuffer(), type: "image/webp" });
  try {
    await decoder.tracks.ready;
    const count = decoder.tracks.selectedTrack?.frameCount;
    if (!count || count > columns) throw Error(`Use an animation of up to ${columns} frames.`);
    const frames = [];
    for (let i = 0; i < count; i++) {
      const {image} = await decoder.decode({frameIndex:i});
      try {
        if (image.displayWidth !== W || image.displayHeight !== H) {
          throw Error(`Each animated frame must be ${W} × ${H} px.`);
        }
        const canvas = cell();
        canvas.getContext("2d").drawImage(image, 0, 0);
        frames.push(canvas);
      } finally {
        image.close();
      }
    }
    return frames;
  } finally {
    decoder.close();
  }
}

async function decodeFile(file, sequence) {
  const head = new Uint8Array(await file.slice(0, 32).arrayBuffer());
  const magic = String.fromCharCode(...head);
  const webp = magic.startsWith("RIFF") && magic.slice(8, 12) === "WEBP";
  if (!webp && !magic.startsWith("\x89PNG\r\n\x1a\n")) throw Error("Select PNG or WebP images.");
  if (webp && magic.slice(12, 16) === "VP8X" && (head[20] & 2)) {
    if (sequence) throw Error("Open one animation at a time or select separate still frames.");
    return decodeClip(file);
  }
  const image = new Image();
  image.src = URL.createObjectURL(file);
  try {
    await image.decode();
    return [image];
  } finally {
    URL.revokeObjectURL(image.src);
  }
}

async function readFiles(files) {
  if (!files.length || files.length > columns) throw Error(`Select 1–${columns} files.`);
  files.sort((a,b) => a.name.localeCompare(b.name, "en", {numeric:true}));
  const images = [];
  for (const file of files) {
    const decoded = await decodeFile(file, files.length > 1);
    if (files.length > 1 && (decoded[0].width !== W || decoded[0].height !== H)) {
      throw Error(`When opening several files, use ${W} × ${H} px frames only.`);
    }
    images.push(...decoded);
  }
  const name = files.length === 1 ? files[0].name : files[0].name + " … " + files[files.length-1].name;
  return describe(images, name);
}

function describe(images, name, pet = null) {
  const {width, height} = images[0];
  if (width === W * columns && [H * rows[1], H * rows[2]].includes(height)) {
    const version = height === H * rows[1] ? 1 : 2;
    return {images, name, pet, version, label:name + " · v" + version};
  }
  if (height !== H || width % W || width > W * columns || width < W) {
    throw Error(`Use a ${W} × ${H} px pose, a strip of up to ${columns} cells or a ${W*columns} × ${H*rows[1]} / ${H*rows[2]} px sheet.`);
  }
  const length = images.length > 1 ? images.length : width / W;
  return {images, name, length, label:name + (length === 1 ? " · Single frame" : " · " + length + " frames")};
}

async function readPet(pet) {
  const image = new Image();
  image.src = (typeof embedded === "string" && embedded) || "../pets/" + pet.id + "/spritesheet.webp";
  await image.decode();
  return describe([image], pet.name, pet);
}

function availableStates() {
  const active = sources.filter(Boolean);
  if (active.every(s => s.length === 1)) return 0;
  return active.every(s => s.version === 2) ? states.length : timing.length;
}

function slotCount(source) {
  return source.length || states[state][1].length;
}

function frameCount() {
  return Math.max(1, ...sources.filter(Boolean).map(slotCount));
}

function locationFor(source, index) {
  const i = Math.min(index, slotCount(source) - 1);
  if (source.length) return [0, source.images.length > 1 ? 0 : i, source.images[i] || source.images[0]];
  if (states[state][0] === "neutral") return [...neutral, source.images[0]];
  return [state + Math.floor(i / columns), i % columns, source.images[0]];
}

function paint(canvas, source, index) {
  const ctx = canvas.getContext("2d");
  ctx.clearRect(0, 0, W, H);
  if (!source) return;
  const [row, col, image] = locationFor(source, index);
  ctx.drawImage(image, col*W, row*H, W, H, 0, 0, W, H);
}

// The detail lens uses native cell coordinates on both versions at every display size.
function inspect() {
  const zoom = Number($("zoom").value);
  const side = 160 / zoom;
  const x = clamp(Math.round(focusX - side/2), 0, W-side);
  const y = clamp(Math.round(focusY - side/2), 0, H-side);
  for (const panel of panels) {
    const native = panel.querySelector(".native");
    if (!native) continue;
    const box = panel.querySelector(".target span").style;
    box.width = side / W * 100 + "%";
    box.height = side / H * 100 + "%";
    box.left = x / W * 100 + "%";
    box.top = y / H * 100 + "%";
    const ctx = panel.querySelector(".detail").getContext("2d");
    ctx.clearRect(0, 0, 160, 160);
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(native, x, y, side, side, 0, 0, 160, 160);
    panel.querySelector(".zoom-label").textContent = "Detail · " + zoom + "×";
  }
}

function pointAt(x, y) {
  focusX = clamp(x, 0, W);
  focusY = clamp(y, 0, H);
  inspect();
}

function preparePanel(panel, index) {
  if (panel.querySelector(".native")) return;
  const surface = panel.querySelector(".surface");
  surface.replaceChildren($("views").content.cloneNode(true));
  const native = panel.querySelector(".native");
  native.setAttribute("aria-label", (index ? "B" : "A") + " native frame. Arrow keys move the zoom area.");
  const move = e => {
    const rect = native.getBoundingClientRect();
    pointAt((e.clientX-rect.left)*W/rect.width, (e.clientY-rect.top)*H/rect.height);
  };
  native.onpointerdown = e => { native.setPointerCapture(e.pointerId); move(e); };
  native.onpointermove = e => { if (native.hasPointerCapture(e.pointerId)) move(e); };
  native.onkeydown = e => {
    const offset = {ArrowLeft:[-1,0], ArrowRight:[1,0], ArrowUp:[0,-1], ArrowDown:[0,1]}[e.key];
    if (!offset) return;
    e.stopPropagation();
    e.preventDefault();
    const delta = e.shiftKey ? 10 : 1;
    pointAt(focusX + offset[0]*delta, focusY + offset[1]*delta);
  };
}

function draw() {
  if (!compare) {
    paint($("screen"), sources[0], frame);
    if (sources[0]) {
      const [row,col] = locationFor(sources[0], frame);
      $("position").textContent = sources[0].length ? "FRAME " + pad(frame+1) : "ROW " + pad(row) + "  /  COL " + pad(col);
    }
    for (const [i,button] of [...$("strip").children].entries()) {
      button.setAttribute("aria-pressed", i === frame);
    }
    return;
  }
  panels.forEach((panel, i) => {
    if (!sources[i]) return;
    paint(panel.querySelector(".native"), sources[i], frame);
    paint(panel.querySelector(".desktop"), sources[i], frame);
  });
  $("scrub").value = frame;
  inspect();
}

function customTiming() {
  return sources.some(s => s?.length > 1 && s.length !== states[state][1].length);
}

function customFrameMs() {
  const field = $("duration");
  return clamp(Math.round(Number(field.value)) || Number(field.defaultValue), Number(field.min), Number(field.max));
}

function render() {
  clearTimeout(timer);
  const total = frameCount();
  const [name, times] = states[state];
  const speed = $("speed").value;
  const custom = customTiming();
  const ms = custom ? customFrameMs() : times[frame];
  const idleFactor = state === idle && !custom && speed !== "sheet" ? idleMultiplier : 1;
  const delay = ms * idleFactor / (Number(speed) || 1);
  $("toggle").textContent = playing && total > 1 ? "Pause" : "Play";
  $("state").textContent = !sources.some(Boolean) ? "No image" : !availableStates() ? "Prototype" : name;
  const status = jumps ? "Loop " + (4-jumps) + "/3 · " : name === "look" ? angle(frame) + " · " : "";
  $("timing").textContent = total === 1 ? (name === "neutral" ? "Neutral pose" : "Still") :
    status + pad(frame+1) + " / " + pad(total) + " · " + delay + " ms";
  draw();
  if (playing && total > 1) timer = setTimeout(() => {
    frame = (frame + 1) % total;
    if (frame === 0 && jumps && --jumps === 0) {
      playing = resumeIdle;
      choose(idle);
    } else render();
  }, delay);
}

function seek(i) {
  if (frameCount() === 1) return;
  playing = false;
  jumps = 0;
  frame = (i + frameCount()) % frameCount();
  render();
}

function choose(i, burst = false) {
  state = i;
  frame = 0;
  jumps = burst ? 3 : 0;
  const count = frameCount();
  const limit = availableStates();
  const custom = customTiming();
  $("duration-field").hidden = !custom;
  $("speed").options[0].textContent = custom ? "1× speed" : "App timing";
  $("speed").options[1].disabled = custom;
  if (custom && $("speed").value === "sheet") $("speed").value = "1";
  for (const id of ["prev", "next", "toggle", "speed"]) $(id).disabled = count === 1;
  if (compare) {
    $("action").replaceChildren();
    states.slice(0,limit).forEach(([name], n) => $("action").add(new Option(name,n)));
    if (!limit) $("action").add(new Option("Still", 0));
    $("action").disabled = !limit;
    $("action").value = state;
    $("scrub").max = count-1;
    $("scrub").disabled = count === 1;
    const shorter = sources.find(s => s && slotCount(s) < count);
    $("hint").textContent = shorter ? "The shorter version holds its last frame until the shared loop ends." :
      `Open a full sheet, horizontal strip or up to ${columns} individual frames for each version.`;
  } else {
    document.querySelector("aside").hidden = !limit;
    document.querySelector(".viewer").classList.toggle("still", !limit);
    $("actions-title").textContent = sources[0]?.length ? "Timing for this action" : "Animation states";
    [...$("states").children].forEach((button,n) => {
      button.hidden = n >= limit;
      button.disabled = button.hidden;
      button.setAttribute("aria-pressed", i === n);
    });
    $("hover-tools").hidden = !sources[0]?.version;
    $("strip").replaceChildren();
    if (count > 1) for (let n = 0; n < count; n++) {
      const b = document.createElement("button"), canvas = cell();
      paint(canvas, sources[0], n);
      b.append(canvas, states[state][0] === "look" ? angle(n) : pad(n+1));
      b.onclick = () => seek(n);
      $("strip").append(b);
    }
  }
  render();
}

function licenseLabel(pet) {
  if (!/^https:\/\//i.test(pet.licenseUrl)) return pet.license;
  const link = document.createElement("a");
  link.href = pet.licenseUrl;
  if (!link.hostname || link.username || link.password) return pet.license;
  link.textContent = pet.license;
  link.target = "_blank";
  link.rel = "noopener noreferrer";
  return link;
}

function updateCredit() {
  const container = $("credit");
  container.textContent = "Local files only";
  sources.forEach((source,i) => {
    const pet = source?.pet;
    if (!pet?.author) return;
    const artist = document.createElement("span");
    artist.textContent = "Art by " + pet.author;
    if (pet.source) artist.title = pet.source;
    container.append(" · " + (compare ? (i ? "B" : "A") + " · " : ""), artist);
    if (pet.license) container.append(" · ", licenseLabel(pet));
    if (pet.changes) container.append(" · " + pet.changes);
  });
}

function picker(slot) {
  return compare ? $(slot ? "source-b" : "source-a") : $("pet");
}

async function load(slot, reader) {
  const ticket = ++tickets[slot];
  const panel = panels[slot];
  panel.setAttribute("aria-busy", "true");
  $("message").textContent = "";
  try {
    const source = await reader();
    if (ticket !== tickets[slot]) return;
    sources[slot] = source;
    const select = picker(slot);
    select.options[0].textContent = source.pet ? "Local file" : source.label;
    select.value = source.pet?.id ?? "";
    select.title = source.label;
    if (compare) preparePanel(panel, slot);
    else {
      $("source").textContent = $("source").title = source.label;
      $("hover").checked = false;
    }
    // A file:// sheet and a picked file can have different canvas security origins.
    // Start with a fresh backing store whenever the artwork changes.
    for (const canvas of panel.querySelectorAll("canvas")) canvas.width = canvas.width;
    updateCredit();
    let next = state < availableStates() ? state : idle;
    if (source.length > 1) {
      const basename = source.name.toLowerCase().replace(/\.(webp|png)$/, "");
      const named = timing.findIndex(([name]) => basename === name);
      if (named >= 0) next = named;
      else if (source.length !== states[next][1].length) {
        const match = timing.findIndex(([, times]) => times.length === source.length);
        if (match >= 0) next = match;
      }
    }
    choose(next);
  } catch (error) {
    if (ticket !== tickets[slot]) return;
    picker(slot).value = sources[slot]?.pet?.id ?? "";
    $("message").textContent = (compare ? (slot ? "B" : "A") + " · " : "") +
      "Could not open the image. " + error.message;
  } finally {
    if (ticket === tickets[slot]) panel.removeAttribute("aria-busy");
  }
}

function bindFileInput(panel, slot) {
  const select = picker(slot);
  const local = new Option(compare ? (slot ? "Revision" : "Reference") : "Local file", "");
  local.disabled = true;
  select.add(local);
  for (const pet of pets) select.add(new Option(pet.name, pet.id));
  select.value = "";
  select.onchange = () => load(slot, () => readPet(pets.find(p => p.id === select.value)));
  const suffix = compare ? (slot ? "-b" : "-a") : "";
  const file = $("file" + suffix);
  const open = () => file.click();
  $("open" + suffix).onclick = open;
  if (compare) $("empty" + suffix).onclick = open;
  const accept = list => {
    const files = Array.from(list);
    if (files.length) load(slot, () => readFiles(files));
  };
  file.onchange = () => { accept(file.files); file.value = ""; };
  panel.ondragover = e => { e.preventDefault(); panel.classList.add("dragging"); };
  panel.ondragleave = e => { if (!panel.contains(e.relatedTarget)) panel.classList.remove("dragging"); };
  panel.ondrop = e => {
    e.preventDefault();
    panel.classList.remove("dragging");
    accept(e.dataTransfer.files);
  };
}

function initViewer() {
  states.forEach(([name, times], i) => {
    const b = document.createElement("button");
    const number = document.createElement("span"), count = document.createElement("span");
    number.className = "number";
    number.textContent = pad(name === "neutral" ? neutral[0] : i);
    count.className = "count";
    count.textContent = pad(times.length);
    b.append(number, name, count);
    b.onclick = () => {
      $("hover").checked = false;
      choose(i);
    };
    $("states").append(b);
  });
  function resize(value) {
    $("size").value = value;
    $("screen").style.width = value + "px";
    $("width").value = value + " px";
    $("bounds").textContent = value + " × " + Math.round(value * H / W) + " CSS PX";
    $("desktop").setAttribute("aria-pressed", Number(value) === 112);
    $("native").setAttribute("aria-pressed", Number(value) === W);
  }
  $("size").oninput = e => resize(e.target.value);
  $("desktop").onclick = () => resize(112);
  $("native").onclick = () => resize(W);
  resize(112);

  function jump() {
    if (!sources[0]?.version || jumps) return;
    resumeIdle = playing;
    playing = true;
    choose(jumping, true);
  }
  $("hover").onchange = () => {
    if (jumps) playing = resumeIdle;
    choose(idle);
  };
  $("screen").onpointerenter = () => { if ($("hover").checked) jump(); };
  $("burst").onclick = jump;

}

function initCompare() {
  $("action").onchange = e => choose(Number(e.target.value));
  $("scrub").oninput = e => seek(Number(e.target.value));
  $("zoom").onchange = inspect;
  $("face").onclick = () => pointAt(W/2, 64);
  $("center").onclick = () => pointAt(W/2, H/2);
  $("feet").onclick = () => pointAt(W/2, 180);
}

$("transport").innerHTML = `
  <div class="group">
    <button id="prev" aria-label="Previous frame">◀</button>
    <button id="toggle" class="primary">Play</button>
    <button id="next" aria-label="Next frame">▶</button>
    <select id="speed" aria-label="Playback speed">
      <option value="1">App timing</option><option value="sheet">Sheet timing</option>
      <option value="0.5">½ speed</option><option value="0.25">¼ speed</option>
    </select>
    <label id="duration-field" hidden>Frame <input id="duration" type="number" min="20" max="5000" value="140"> ms</label>
  </div>
  <div class="group"><strong id="state"></strong><span id="timing"></span></div>`;
$("prev").onclick = () => seek(frame-1);
$("next").onclick = () => seek(frame+1);
$("toggle").onclick = () => { playing = !playing; render(); };
$("speed").onchange = render;
$("duration").onchange = e => {
  e.target.value = customFrameMs();
  render();
};
for (const name of ["Grid", "Light", "Dark"]) {
  const b = document.createElement("button");
  b.textContent = name;
  b.setAttribute("aria-pressed", name === "Grid");
  b.onclick = () => {
    document.body.dataset.bg = name.toLowerCase();
    for (const item of $("surfaces").children) item.setAttribute("aria-pressed", item === b);
  };
  $("surfaces").append(b);
}
document.addEventListener("keydown", e => {
  if (e.altKey || e.ctrlKey || e.metaKey || e.target.matches("input, select, textarea")) return;
  if (e.key === "ArrowLeft") seek(frame-1);
  else if (e.key === "ArrowRight") seek(frame+1);
  else if (e.code === "KeyK" || (e.code === "Space" && !e.target.matches("button"))) $("toggle").click();
  else return;
  e.preventDefault();
});
document.addEventListener("dragover", e => e.preventDefault());
document.addEventListener("drop", e => e.preventDefault());
panels.forEach(bindFileInput);
if (compare) initCompare();
else initViewer();
choose(idle);
const initial = pets.find(p => p.id === location.hash.slice(1)) || pets[0];
if (initial) load(0, () => readPet(initial));
})();
