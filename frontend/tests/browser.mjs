import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { chromium } from "playwright-core";
import { mkdir } from "node:fs/promises";
const url = "http://127.0.0.1:8787";
const browser = await chromium.launch({ channel: "chrome", headless: true });
const out = "../var/screenshots";
await mkdir(out, { recursive: true });
try {
  const page = await browser.newPage({
    viewport: { width: 1440, height: 960 },
  });
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.goto(url);
  const button = (name) => page.getByRole("button", { name, exact: true });
  const cards = page.locator("article");
  await cards.first().waitFor();
  assert.equal(await cards.count(), 9);
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: out + "/library.png" });
  await page
    .getByRole("button", { name: /^Bookmark / })
    .first()
    .click();
  await page.reload();
  await page.getByRole("button", { name: /^Saved 1/ }).click();
  assert.equal(await cards.count(), 1);
  await page.getByRole("button", { name: /^Remove bookmark/ }).click();
  assert.equal(await cards.count(), 0);
  await page.getByRole("button", { name: /^All resources/ }).click();
  await page.getByRole("searchbox").fill("round robin");
  await page
    .getByText(/p. 1 ·/)
    .first()
    .waitFor();
  assert.equal(await cards.count(), 1);
  if (process.env.SETHU_TEST_RELATED === "1") {
    const result = page.waitForResponse(
      (r) => r.url().includes("semantic=true"),
      { timeout: 65000 },
    );
    await button("Related").click();
    assert.equal((await result).status(), 200);
    await page
      .getByText(/p. 1 ·/)
      .first()
      .waitFor();
    await button("Related").click();
  }
  await page.getByRole("searchbox").fill("");
  await button("List view").click();
  await button("Grid view").click();
  await page.getByText("Operator sign in").click();
  await page.locator('input[type="password"]').fill("invalid-for-test");
  await button("Use token").click();
  await page.getByRole("alert").waitFor();
  await button("Close").click();
  await button("Experiments").click();
  await page.getByText("Deadline fulfillment").waitFor();
  await page.screenshot({ path: out + "/research.png" });
  assert.equal(page.url(), url + "/#lab");
  await page.getByLabel("Preset").selectOption({ label: "Exam rush" });
  await page.getByText(/Controls changed/).waitFor();
  const comparison = page.waitForResponse((r) =>
    r.url().endsWith("/experiments/compare"),
  );
  await button("Run experiment").click();
  const data = await (await comparison).json();
  assert.equal(data.config.users, 200);
  assert.equal(data.results.length, 5);
  await page.getByText(/Controls changed/).waitFor({ state: "hidden" });
  assert.equal(
    await page.locator(".board[aria-pressed=true] span").nth(1).innerText(),
    (100 * Math.max(...data.results.map((r) => r.arrival_rate))).toFixed(1) +
      "%",
  );
  await button("Play replay").click();
  await button("Pause replay").click();
  await page.getByLabel("Replay time").press("Home");
  await page.getByText("0:00 / 10:00", { exact: true }).waitFor();
  await page.getByLabel("Replay metric").selectOption("bytes");
  const file = page.waitForEvent("download");
  await button("JSON").click();
  const stream = await (await file).createReadStream();
  const chunks = [];
  for await (const chunk of stream) chunks.push(chunk);
  assert.deepEqual(JSON.parse(Buffer.concat(chunks)), data);
  const csv = page.waitForEvent("download");
  await button("CSV").click();
  const lines = [];
  for await (const chunk of await (await csv).createReadStream())
    lines.push(chunk);
  const [header, ...records] = Buffer.concat(lines).toString().split("\n");
  assert.equal(records.length, data.results.length);
  assert.equal(
    records[0].split(",")[header.split(",").indexOf("users")],
    "200",
  );
  await button("Saved studies").click();
  await page.getByText(/Original study/).waitFor();
  await page.setViewportSize({ width: 390, height: 844 });
  await page.reload();
  await page.getByText("Deadline fulfillment").waitFor();
  await page.locator(".race").scrollIntoViewIfNeeded();
  assert(await page.evaluate(() => document.body.scrollWidth <= innerWidth));
  await page.screenshot({ path: out + "/lab-mobile.png" });
  await page.setViewportSize({ width: 1440, height: 960 });
  console.log(
    "Experiment presets, replay, ranking, JSON export, saved studies and mobile lab passed",
  );
  await button("Resource library").click();
  await page.setViewportSize({ width: 390, height: 844 });
  await page.screenshot({ path: out + "/mobile.png" });
  assert(
    await page
      .locator(".tabs")
      .evaluate((el) => el.scrollWidth <= el.clientWidth),
  );
  assert(await page.evaluate(() => document.body.scrollWidth <= innerWidth));
  await button("Open navigation").click();
  await button("Analytics").click();
  await page.getByText("Local bytes served").waitFor();
  await button("Open navigation").click();
  await button("Resource library").click();
  if (process.env.SETHU_TEST_TRANSFER === "1") {
    const request = button("Request").first();
    await request.click();
    const label = await page
      .locator("dialog select")
      .first()
      .locator("option:checked")
      .innerText();
    const peer = await browser.newPage();
    const analytics = async () =>
      (await page.request.get(url + "/api/v1/analytics")).json();
    const before = await analytics();
    const catalog = await (
      await page.request.get(url + "/api/v1/resources")
    ).json();
    const selected = catalog.items.find((item) => item.title === label);
    assert.equal(selected.status, "available");
    await peer.goto(url);
    const peerFile = peer.locator("article").filter({ hasText: label });
    await peerFile
      .getByRole("button", { name: "Request", exact: true })
      .click();
    const receipts = await Promise.all(
      [page, peer].map(async (client) => {
        const response = client.waitForResponse(
          (r) =>
            r.url().endsWith("/requests") && r.request().method() === "POST",
        );
        await client
          .getByRole("button", { name: "Submit request", exact: true })
          .click();
        const result = await response;
        assert.equal(result.status(), 201);
        return result.json();
      }),
    );
    assert.notEqual(receipts[0].id, receipts[1].id);
    assert(receipts.every((r) => r.resource === selected.id));
    await page.getByRole("button", { name: /^My requests 1/ }).click();
    assert.equal(await cards.count(), 1);
    const file = page.locator("article").filter({ hasText: label });
    await file.getByText("Available offline").waitFor({ timeout: 35000 });
    await peerFile.getByText("Available offline").waitFor();
    const body = await (
      await peer.request.get(
        url + "/api/v1/resources/" + selected.id + "/content",
      )
    ).body();
    assert.equal(createHash("sha256").update(body).digest("hex"), selected.id);
    const after = await analytics();
    assert.equal(after.merged - (before.merged ?? 0), 1);
    assert.equal(after.upstream - (before.upstream ?? 0), selected.size);
    await peer.close();
    console.log(
      "Two isolated browser sessions, distinct receipts, one shared payload and verified digest",
      selected.size,
      "bytes",
    );
    await button("Details for " + label).click();
    await page.getByText("My request · On time").waitFor();
    await button("Close").click();
    const [doc] = await Promise.all([
      page.waitForEvent("popup"),
      file.getByText("Open").click(),
    ]);
    await doc.waitForLoadState();
    assert((await doc.locator("body").innerText()).includes("PRACTICE"));
    await button("Clear tab history").click();
    assert.equal(await cards.count(), 0);
    console.log("Shared download and local open passed", label);
  }
  assert.deepEqual(errors, []);
  console.log(
    "Library, search, layouts, mobile navigation and analytics passed",
  );
} finally {
  await browser.close();
}
