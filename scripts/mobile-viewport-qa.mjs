import { chromium } from "playwright";
import fs from "node:fs";
import path from "node:path";

const base = process.env.NAKSHATRA_QA_URL || "http://127.0.0.1:4173/nakshatra-app-preview/";
const output = "mobile-qa-artifacts";
fs.mkdirSync(output, { recursive: true });

const sizes = [
  { name: "narrow-320x640", width: 320, height: 640 },
  { name: "medium-360x800", width: 360, height: 800 },
  { name: "large-412x915", width: 412, height: 915 },
];

const browser = await chromium.launch({ headless: true });
const failures = [];
try {
  for (const size of sizes) {
    const page = await browser.newPage({
      viewport: { width: size.width, height: size.height },
      deviceScaleFactor: 2,
      isMobile: true,
      hasTouch: true,
    });
    page.on("pageerror", error => failures.push(size.name + ": " + error.message));
    await page.goto(base, { waitUntil: "networkidle", timeout: 60000 });
    await page.waitForTimeout(800);

    const checkOverflow = async (label) => {
      const metrics = await page.evaluate(() => ({
        viewport: window.innerWidth,
        document: document.documentElement.scrollWidth,
        body: document.body.scrollWidth,
      }));
      if (metrics.document > size.width + 1 || metrics.body > size.width + 1) {
        failures.push(size.name + " " + label + " horizontal overflow: " + JSON.stringify(metrics));
      }
    };

    if (!(await page.getByText("Your Vedic astrology companion", { exact: true }).count())) {
      failures.push(size.name + " English header tagline is not English");
    }
    await checkOverflow("home-en");
    await page.screenshot({ path: path.join(output, size.name + "-home-en.png"), fullPage: true });

    const hindiToggle = page.getByText("हिंदी", { exact: true }).last();
    await hindiToggle.click();
    await page.waitForTimeout(250);
    if (!(await page.getByText("आपका ज्योतिष साथी", { exact: true }).count())) {
      failures.push(size.name + " Hindi header tagline missing");
    }
    if (!(await page.getByText("तारों में छिपे संकेतों को", { exact: false }).count())) {
      failures.push(size.name + " Hindi home heading missing");
    }
    await checkOverflow("home-hi");
    await page.screenshot({ path: path.join(output, size.name + "-home-hi.png"), fullPage: true });

    for (const tab of ["होम", "कुंडली", "ऋषि", "रिपोर्ट", "प्रोफ़ाइल"]) {
      const target = page.getByText(tab, { exact: true }).last();
      if (!(await target.count())) {
        failures.push(size.name + " navigation tab missing: " + tab);
        continue;
      }
      await target.click();
      await page.waitForTimeout(180);
      await checkOverflow("tab-" + tab);
      await page.screenshot({ path: path.join(output, size.name + "-tab-" + tab.replace(/[^a-zA-Z0-9]/g, "_") + ".png"), fullPage: true });
    }

    await page.getByText("होम", { exact: true }).last().click();
    await page.waitForTimeout(150);
    const panchang = page.getByText("दैनिक पंचांग", { exact: true }).first();
    if (await panchang.count()) {
      await panchang.click();
      await page.waitForTimeout(250);
      await checkOverflow("panchang-feature");
      await page.screenshot({ path: path.join(output, size.name + "-panchang.png"), fullPage: true });
    } else {
      failures.push(size.name + " Panchang card missing");
    }

    await page.close();
  }
} finally {
  await browser.close();
}

if (failures.length) {
  console.error(failures.join("\n"));
  process.exit(1);
}
console.log("Mobile viewport QA passed at 320x640, 360x800 and 412x915 in English and Hindi. Screenshots saved.");
