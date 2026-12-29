import { chromium } from "playwright-core";
import assert from "node:assert/strict";
const origin = process.argv[2];
const live = process.argv[3] === "--paid";
assert.match(origin, /^http:\/\/127\.0\.0\.1:\d+$/);
const browser = await chromium.launch({
  executablePath:
    process.env.CHROMIUM_PATH || "/usr/bin/chromium-headless-shell",
  args: ["--disable-background-networking", "--disable-dev-shm-usage"],
});
try {
  const page = await browser.newPage({
    viewport: { width: 1280, height: 900 },
  });
  const errors = [];
  page.on("pageerror", (err) => errors.push(err.name));
  page.setDefaultTimeout(16000);
  await page.route("**/*", (route) =>
    route
      .request()
      .url()
      .startsWith(origin + "/")
      ? route.continue()
      : route.abort(),
  );
  await page.goto(origin);
  const btn = (name) => page.getByRole("button", { name });
  await page.getByRole("heading", { name: "Incident workspace" }).waitFor();
  const search = page.getByRole("textbox", { name: "Filter incidents" });
  await search.fill("timeout");
  await btn(/Payment · Timeout/)
    .first()
    .focus();
  await page.keyboard.press("Enter");
  await page.getByRole("heading", { name: "Payment · Timeout" }).waitFor();
  let release;
  const hold = new Promise((resolve) => { release = resolve; });
  await page.route("**/investigations", async (route) => {
    await hold;
    await route.continue();
  }, { times: 1 });
  assert.equal(await page.getByText(/Live OpenAI/).isVisible(), live);
  const saved = page.waitForResponse(
    (res) => res.url().endsWith("/investigations") && res.request().method() === "POST",
    { timeout: 60000 },
  );
  await btn("Run investigation").click();
  await page.getByText("Investigating…").waitFor();
  assert.ok(await btn("Run investigation").isDisabled());
  release();
  const result = await saved;
  assert.equal(result.status(), 201);
  const report = await result.json();
  assert.equal(report.audit.provider, live ? "openai" : "offline");
  if (live) {
    await page.getByText("OpenAI · " + report.audit.model).waitFor();
    await page.getByText(/output tokens/).waitFor();
    assert.ok(report.audit.cost_nusd > 0);
    console.log("Live report", JSON.stringify(report.audit));
  } else {
    await page.getByText("Offline · deterministic").waitFor();
  }
  await page.getByText("Competing hypotheses", { exact: false }).waitFor();
  await page.getByText("Runbook sources").waitFor();
  await search.fill("");
  await search.blur();
  if (process.env.CONSOLE_CAPTURE) {
    await page.screenshot({ path: process.env.CONSOLE_CAPTURE, fullPage: true });
  }
  await page.locator(".ref").first().click();
  await page.locator("details[open]").first().waitFor();
  await btn("Acknowledge").click();
  await btn("Resolve").waitFor();
  await page.reload();
  await btn(/Payment · Timeout/)
    .first()
    .click();
  await btn("Run again").waitFor();
  await page.getByText(report.analysis.summary, { exact: true }).waitFor();
  await btn("Resolve").click();
  await page.locator(".history").filter({ hasText: "Resolved" }).waitFor();
  await page.setViewportSize({ width: 390, height: 844 });
  assert.ok(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  );
  await page.route(
    "**/api/incidents",
    (route) => route.fulfill({ status: 503, body: "{}" }),
    { times: 1 },
  );
  await btn("Refresh").click();
  await page.getByRole("alert").waitFor();
  await btn("Refresh").click();
  await btn("Run again").waitFor();
  if (live) {
    assert.equal(await page.locator(".row").count(), 4);
    for (const title of [
      "Payment · Invalid response",
      "Inventory · HTTP error",
      "Inventory · Latency",
    ]) {
      await btn(new RegExp(title)).click();
      await page.getByRole("heading", { name: title }).waitFor();
      const response = page.waitForResponse(
        (res) => res.url().endsWith("/investigations") && res.request().method() === "POST",
        { timeout: 60000 },
      );
      await btn("Run investigation").click();
      const savedReport = await response;
      assert.equal(savedReport.status(), 201);
      const liveReport = await savedReport.json();
      assert.equal(liveReport.audit.provider, "openai");
      await page.getByText(liveReport.analysis.summary, { exact: true }).waitFor();
      await page.getByText("Runbook sources").waitFor();
      console.log("Live report", JSON.stringify(liveReport.audit));
    }
  }
  assert.deepEqual(errors, []);
  console.log(
    "Browser workflow passed: filter, keyboard, investigation, citations, lifecycle, persistence, mobile width and recovery",
  );
} finally {
  await browser.close();
}
