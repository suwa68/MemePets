// Optional offline checks for the local HTML tools. See CONTRIBUTING.md.
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const { chromium } = require("playwright");

const root = path.resolve(__dirname, "..");
const viewer = path.join(root, "previews/index.html");
const compare = path.join(root, "previews/compare.html");
const example = path.join(root, "previews/yajuu-senpai/running.webp");

async function check(browser) {
  const page = await browser.newPage({ offline: true, reducedMotion: "reduce" });
  const errors = [];
  page.on("pageerror", e => errors.push(e.message));
  page.on("request", r => { if (/^https?:/.test(r.url())) errors.push(r.url()); });
  page.on("console", msg => { if (msg.type() === "error") errors.push(msg.text()); });
  page.setDefaultTimeout(5000);
  const text = selector => page.locator(selector).textContent();
  const ready = () => page.locator('[aria-busy="true"]').waitFor({ state: "hidden" });
  const open = async (selector, files) => {
    await page.setInputFiles(selector, files);
    await ready();
  };
  const tile = async (name, width, height, color) => {
    const pixels = await page.evaluate(({ width, height, color }) => {
      const c = document.createElement("canvas");
      c.width = width;
      c.height = height;
      const g = c.getContext("2d");
      g.fillStyle = color;
      g.fillRect(0, 0, width, height);
      return c.toDataURL().split(",")[1];
    }, { width, height, color });
    return { name, mimeType: "image/png", buffer: Buffer.from(pixels, "base64") };
  };
  const pixel = selector => page.locator(selector).evaluate(c => [...c.getContext("2d").getImageData(0,0,1,1).data]);
  const state = name => page.locator("#states button").filter({ hasText: name }).first().click();
  const responsive = async () => {
    for (const width of [320, 375, 768, 1024, 1121, 1280]) {
      await page.setViewportSize({ width, height: 850 });
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true, "overflow at " + width);
      for (const canvas of await page.locator(".native").all()) {
        const frameWidth = (await canvas.boundingBox()).width;
        const caption = await canvas.locator("xpath=ancestor::figure/figcaption").innerText();
        assert.equal(caption, frameWidth === 192 ? "Native · 192 px" : "Native · fit");
      }
    }
  };

  await page.goto(pathToFileURL(viewer).href + "#yajuu-senpai");
  await ready();
  assert.equal(await text("#message"), "");
  assert.equal(await page.locator("#states button:visible").count(), 9);
  assert.match(await text("#credit"), /suwa68/);
  const license = page.locator("#credit a");
  const ccUrl = "https://creativecommons.org/licenses/by-nc/4.0/";
  assert.equal(await license.textContent(), "CC BY-NC 4.0");
  assert.equal(await license.getAttribute("href"), ccUrl);
  assert.equal(await text("#toggle"), "Play");
  assert.match(await text("#timing"), /1680 ms/);
  await page.selectOption("#speed", "sheet");
  assert.match(await text("#timing"), /280 ms/);
  const {timing} = JSON.parse(await text("#animation-spec"));
  for (const [row, [name, times]] of timing.entries()) {
    await page.locator("#states button").nth(row).click();
    assert.equal(await text("#state"), name);
    assert.equal(await page.locator("#strip button").count(), times.length);
    for (const ms of times) {
      assert.ok((await text("#timing")).endsWith(` · ${ms} ms`), name);
      await page.keyboard.press("ArrowRight");
    }
    assert.match(await text("#timing"), /^01 \/ /);
  }
  await state("idle");
  await responsive();

  const now = new Date("2026-01-01T12:00:00Z");
  await page.clock.install({time: now});
  await page.clock.pauseAt(new Date(+now + 1000));
  await page.check("#hover");
  await page.hover("#screen");
  assert.equal(await text("#state"), "jumping");
  await page.clock.runFor(2519);
  assert.match(await text("#timing"), /Loop 3\/3/);
  await page.clock.runFor(1);
  assert.equal(await text("#state"), "idle");
  assert.equal(await text("#toggle"), "Play");
  await page.click("#burst");
  await state("review");
  await page.clock.runFor(2800);
  assert.equal(await text("#state"), "review");
  await page.keyboard.press("ArrowLeft");
  assert.equal(await text("#toggle"), "Play");
  await page.keyboard.press("k");
  assert.equal(await text("#toggle"), "Pause");
  await page.keyboard.press("k");

  const red = await tile("2.png", 192, 208, "red");
  const blue = await tile("10.png", 192, 208, "blue");
  await open("#file", [blue, red]);
  assert.equal(await page.locator("#strip button").count(), 2);
  assert.deepEqual(await pixel("#screen"), [255,0,0,255]);
  await page.click("#next");
  assert.deepEqual(await pixel("#screen"), [0,0,255,255]);
  await page.fill("#duration", "90");
  await page.press("#duration", "Tab");
  assert.match(await text("#timing"), /90 ms/);
  await open("#file", await tile("wave.png", 768, 208, "green"));
  assert.equal(await text("#state"), "waving");
  await open("#file", await tile("bad.png", 13, 12, "green"));
  assert.match(await text("#message"), /Could not open/);
  assert.equal(await text("#state"), "waving");
  await open("#file", red);
  assert.equal(await text("#message"), "");
  assert.equal(await text("#state"), "Prototype");
  assert.equal(await page.locator("#toggle").isDisabled(), true);
  assert.doesNotMatch(await text("#credit"), /suwa68/);
  assert.equal(await license.count(), 0);
  await open("#file", await tile("v2.png", 1536, 2288, "purple"));
  await state("look");
  assert.equal(await page.locator("#strip button").count(), 16);
  for (let i = 0; i < 16; i++) {
    assert.ok((await text("#timing")).startsWith(`${i * 22.5}° · `));
    await page.keyboard.press("ArrowRight");
  }
  await page.click("#prev");
  assert.equal(await text("#position"), "ROW 10  /  COL 07");
  assert.match(await text("#timing"), /337.5°/);
  await state("neutral");
  assert.equal(await text("#position"), "ROW 00  /  COL 06");
  assert.equal(await text("#timing"), "Neutral pose");
  await page.clock.resume();

  await page.goto(pathToFileURL(compare).href + "#yajuu-senpai");
  await ready();
  assert.deepEqual(JSON.parse(await text("#animation-spec")).timing, timing);
  await open("#file-b", example);
  assert.equal(await text("#message"), "");
  assert.equal(await text("#state"), "running");
  assert.equal(await page.locator(".native").count(), 2);
  await page.locator("#scrub").fill("3");
  assert.match(await text("#timing"), /04 \/ 06/);
  await page.selectOption("#zoom", "8");
  await page.locator(".native").last().click({ position: { x: 72, y: 102 } });
  const boxes = await page.locator(".target span").evaluateAll(nodes => nodes.map(n => n.style.cssText));
  assert.equal(boxes[0], boxes[1]);
  assert.match(boxes[0], /left:/);
  await page.getByRole("button", {name:"Dark", exact:true}).click();
  assert.equal(await page.locator("body").getAttribute("data-bg"), "dark");
  await responsive();
  await open("#file-a", [red, blue]);
  await open("#file-b", [blue, red, await tile("12.png", 192, 208, "yellow")]);
  await page.locator("#scrub").fill("2");
  assert.deepEqual(await pixel('[data-slot="0"] .native'), [0,0,255,255]);
  assert.deepEqual(await pixel('[data-slot="1"] .detail'), [255,255,0,255]);
  assert.match(await text("#hint"), /holds its last frame/);
  await page.selectOption("#source-a", "yajuu-senpai");
  await ready();
  assert.match(await text("#credit"), /suwa68/);

  // Reuse a single sheet for temporary credit records without publishing test pets.
  const entries = await text("#pet-list");
  const sample = JSON.parse(entries).find(p => p.id === "yajuu-senpai");
  const other = { id: "other", name: "Other", author: "River", source: "Original test art",
    license: "Artist terms", licenseUrl: "https://example.org/terms", changes: "Revised <wave>" };
  const invalid = { ...other, id: "invalid", licenseUrl: "javascript:void(0)" };
  const sheet = path.join(root, "pets/yajuu-senpai/spritesheet.webp");
  await page.evaluate(url => { window.embedded = url; }, pathToFileURL(sheet).href);
  const template = readFileSync(compare, "utf8").replaceAll("\r\n", "\n");
  await page.setContent(template.replace(entries, () => JSON.stringify([sample, other, invalid])));
  await ready();
  await page.selectOption("#source-b", "other");
  await ready();
  assert.match(await text("#credit"), /A · Art by suwa68 .* B · Art by River · Artist terms · Revised <wave>/);
  assert.deepEqual(await license.evaluateAll(links => links.map(a => a.href)), [ccUrl, other.licenseUrl]);
  assert.equal(await page.locator("#credit span").last().getAttribute("title"), other.source);
  await responsive();
  await open("#file-a", red);
  assert.equal(await license.getAttribute("href"), other.licenseUrl);
  assert.doesNotMatch(await text("#credit"), /suwa68/);
  await page.selectOption("#source-b", "invalid");
  await ready();
  assert.equal(await license.count(), 0);
  assert.match(await text("#credit"), /Artist terms/);
  assert.deepEqual(errors, []);
}

(async () => {
  const browser = await chromium.launch({ headless: true });
  try {
    await check(browser);
    console.log("Offline viewer and comparison checks passed.");
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
