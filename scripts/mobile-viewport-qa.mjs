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
    await page.goto(base, { waitUntil: "domcontentloaded", timeout: 30000 });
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

    // Exercise the English birth form before switching language.
    await page.getByText("Charts", { exact: true }).last().click();
    await page.waitForTimeout(150);
    const englishName = page.getByPlaceholder("e.g. Aanya Sharma");
    const englishDate = page.getByPlaceholder("24/04/2007");
    const englishTime = page.getByPlaceholder("10:21 PM");
    const englishPlace = page.getByPlaceholder("Jaipur, Rajasthan, India");
    for (const [label, input] of [["name", englishName], ["date", englishDate], ["time", englishTime], ["place", englishPlace]]) {
      if (!(await input.count()) || !(await input.isVisible())) failures.push(size.name + " English birth form field missing: " + label);
    }
    if (await englishName.count()) await englishName.fill("Preview Test");
    if (await englishDate.count()) await englishDate.fill("24/04/2007");
    if (await englishTime.count()) await englishTime.fill("10:21 PM");
    if (await englishPlace.count()) await englishPlace.fill("Jaipur, Rajasthan, India");
    const englishContinue = page.getByText("Continue →", { exact: true });
    if (!(await englishContinue.count()) || !(await englishContinue.last().isVisible())) failures.push(size.name + " English birth form continue action missing");
    await checkOverflow("birth-form-en");
    await page.screenshot({ path: path.join(output, size.name + "-birth-form-en.png"), fullPage: true });
    await page.getByText("Home", { exact: true }).last().click();
    await page.waitForTimeout(120);

    // Compatibility role controls must follow the selected English language.
    const englishMatch = page.getByText("Kundli Matching", { exact: true }).last();
    if (await englishMatch.count()) {
      await englishMatch.click();
      await page.waitForTimeout(180);
      for (const label of ["Person 1 as groom", "Person 1 as bride"]) {
        if (!(await page.getByText(label, { exact: true }).count())) failures.push(size.name + " English compatibility role option missing: " + label);
      }
      if (await page.getByText("पहला व्यक्ति वर के रूप में", { exact: true }).count() || await page.getByText("पहला व्यक्ति वधू के रूप में", { exact: true }).count()) failures.push(size.name + " Hindi compatibility role leaked into English mode");
      if (!(await page.getByText("Calculations and traditional interpretations are shown separately. Results are not guaranteed predictions.", { exact: true }).count())) failures.push(size.name + " English feature disclaimer missing on compatibility");
      await checkOverflow("compatibility-feature-en");
      await page.getByText("← Back to home", { exact: true }).last().click();
      await page.waitForTimeout(120);
    } else failures.push(size.name + " English compatibility card missing");

    const hindiToggle = page.getByText("हिंदी", { exact: true }).last();
    await hindiToggle.click();
    await page.waitForTimeout(250);
    if (!(await page.getByText("आपका ज्योतिष साथी", { exact: true }).count())) {
      failures.push(size.name + " Hindi header tagline missing");
    }
    if (!(await page.getByText("तारों में छिपे संकेतों को", { exact: false }).count())) {
      failures.push(size.name + " Hindi home heading missing");
    }
    for (const englishTab of ["Home", "Charts", "Reports", "Profile"]) {
      if (await page.getByText(englishTab, { exact: true }).count()) failures.push(size.name + " English navigation label leaked in Hindi mode: " + englishTab);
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

    // Exercise the Hindi birth form, focus/scroll behavior and primary action
    // without submitting personal data or consuming backend rate limits.
    await page.getByText("कुंडली", { exact: true }).last().click();
    await page.waitForTimeout(180);
    const nameInput = page.getByPlaceholder("जैसे, आन्या शर्मा");
    const dateInput = page.getByPlaceholder("दिन/महीना/वर्ष");
    const timeInput = page.getByPlaceholder("22:21");
    const placeInput = page.getByPlaceholder("जयपुर, राजस्थान, भारत");
    for (const [label, input] of [["name", nameInput], ["date", dateInput], ["time", timeInput], ["place", placeInput]]) {
      if (!(await input.count()) || !(await input.isVisible())) failures.push(size.name + " Hindi birth form field missing: " + label);
    }
    if (await nameInput.count()) await nameInput.fill("परीक्षण उपयोगकर्ता");
    if (await dateInput.count()) await dateInput.fill("24/04/2007");
    if (await timeInput.count()) {
      await timeInput.focus();
      await timeInput.evaluate(el => el.scrollIntoView({ block: "center" }));
      const box = await timeInput.boundingBox();
      if (!box || box.y < 0 || box.y + box.height > size.height) failures.push(size.name + " focused birth-time field is outside the visible viewport");
      await timeInput.fill("22:21");
    }
    if (await placeInput.count()) await placeInput.fill("जयपुर, राजस्थान, भारत");
    const continueAction = page.getByText("आगे बढ़ें →", { exact: true });
    if (!(await continueAction.count()) || !(await continueAction.last().isVisible())) failures.push(size.name + " Hindi birth form continue action missing");
    await checkOverflow("birth-form-hi");
    await page.screenshot({ path: path.join(output, size.name + "-birth-form-hi.png"), fullPage: true });

    // Check that the Rishi composer and Reports controls remain reachable.
    await page.getByText("ऋषि", { exact: true }).last().click();
    await page.waitForTimeout(150);
    const rishiInput = page.getByPlaceholder("मेरा दसवाँ भाव करियर के बारे में क्या बताता है?");
    if (!(await rishiInput.count()) || !(await rishiInput.isVisible())) failures.push(size.name + " Hindi Rishi composer missing");
    if (await rishiInput.count()) await rishiInput.fill("मेरे करियर के बारे में बताइए");
    const sendAction = page.getByText("ऋषि को भेजें →", { exact: true });
    if (!(await sendAction.count()) || !(await sendAction.last().isVisible())) failures.push(size.name + " Hindi Rishi send action missing");
    await checkOverflow("rishi-composer-hi");
    await page.screenshot({ path: path.join(output, size.name + "-rishi-composer-hi.png"), fullPage: true });

    await page.getByText("रिपोर्ट", { exact: true }).last().click();
    await page.waitForTimeout(150);
    const reportAction = page.getByText("५०-पृष्ठ की पीडीएफ बनाएँ और डाउनलोड करें →", { exact: true });
    if (!(await reportAction.count()) || !(await reportAction.last().isVisible())) failures.push(size.name + " Hindi 50-page report action missing");
    await checkOverflow("reports-hi");
    await page.screenshot({ path: path.join(output, size.name + "-reports-hi.png"), fullPage: true });

    await page.getByText("होम", { exact: true }).last().click();
    await page.waitForTimeout(150);
    const panchang = page.getByText("दैनिक पंचांग", { exact: true }).first();
    if (await panchang.count()) {
      await panchang.click();
      await page.waitForTimeout(250);
      if (!(await page.getByText("गणनाएँ और पारंपरिक व्याख्याएँ", { exact: false }).count())) failures.push(size.name + " Hindi feature disclaimer missing on Panchang");
      if (await page.getByText("Calculations and traditional interpretations are shown separately. Results are not guaranteed predictions.", { exact: true }).count()) failures.push(size.name + " English feature disclaimer leaked into Hindi Panchang");
      if (!(await page.getByText("शहर / स्थान", { exact: true }).count())) failures.push(size.name + " Hindi Panchang place label missing");
      if (!(await page.getByText("तिथि (वर्ष-महीना-दिन)", { exact: true }).count())) failures.push(size.name + " Hindi Panchang date label missing");
      await checkOverflow("panchang-feature");
      await page.screenshot({ path: path.join(output, size.name + "-panchang.png"), fullPage: true });
    } else {
      failures.push(size.name + " Panchang card missing");
    }

    const backHome = async () => {
      const back = page.getByText("← होम पर जाएँ", { exact: true });
      if (await back.count()) await back.last().click();
      await page.waitForTimeout(160);
    };
    await backHome();

    // Exercise the other chart-driven feature screens without sending requests.
    const horoscopeCard = page.getByText("दैनिक राशिफल", { exact: true }).last();
    if (await horoscopeCard.count()) {
      await horoscopeCard.click();
      await page.waitForTimeout(180);
      if (!(await page.getByText("दैनिक राशिफल", { exact: true }).last().isVisible())) failures.push(size.name + " Hindi horoscope screen title is not visible at the top");
      if (!(await page.getByText("अभी गणना करें →", { exact: true }).count())) failures.push(size.name + " Hindi horoscope calculate action missing");
      await checkOverflow("horoscope-feature");
      await page.screenshot({ path: path.join(output, size.name + "-horoscope.png"), fullPage: true });
      await backHome();
    } else failures.push(size.name + " Hindi horoscope card missing");

    const matchCard = page.getByText("कुंडली मिलान", { exact: true }).last();
    if (await matchCard.count()) {
      await matchCard.click();
      await page.waitForTimeout(180);
      if (!(await page.getByText("कुंडली मिलान", { exact: true }).last().isVisible())) failures.push(size.name + " Hindi compatibility title is not visible at the top");
      for (const label of ["पहला व्यक्ति वर के रूप में", "पहला व्यक्ति वधू के रूप में"]) {
        if (!(await page.getByText(label, { exact: true }).count())) failures.push(size.name + " Hindi compatibility role option missing: " + label);
      }
      if (!(await page.getByText("दूसरे व्यक्ति का नाम", { exact: true }).count())) failures.push(size.name + " Hindi second-person name label missing");
      if (await page.getByText("Second person’s name", { exact: true }).count()) failures.push(size.name + " English compatibility label leaked into Hindi mode");
      const hindiRoleGuidance = "वर्ण और गण की दिशात्मक गणना के लिए पारंपरिक भूमिका चुनें, फिर दूसरे व्यक्ति का विवरण भरें।";
      const englishRoleGuidance = "Choose the traditional role used for directional Varna/Gana scoring, then enter person 2.";
      if (!(await page.getByText(hindiRoleGuidance, { exact: true }).count())) failures.push(size.name + " Hindi compatibility role guidance missing");
      if (await page.getByText(englishRoleGuidance, { exact: true }).count()) failures.push(size.name + " English compatibility role guidance leaked into Hindi mode");
      const secondName = page.getByPlaceholder("पूरा नाम");
      const secondDate = page.getByPlaceholder("दिन/महीना/वर्ष");
      const secondTime = page.getByPlaceholder("22:21");
      const secondPlace = page.getByPlaceholder("शहर, राज्य, देश");
      for (const [label, input] of [["name", secondName], ["date", secondDate], ["time", secondTime], ["place", secondPlace]]) {
        if (!(await input.count()) || !(await input.isVisible())) failures.push(size.name + " Hindi compatibility field missing: " + label);
      }
      await checkOverflow("compatibility-feature");
      await page.screenshot({ path: path.join(output, size.name + "-compatibility.png"), fullPage: true });
      await backHome();
    } else failures.push(size.name + " Hindi compatibility card missing");

    const remediesCard = page.getByText("उपाय और मार्गदर्शन", { exact: true }).last();
    if (await remediesCard.count()) {
      await remediesCard.click();
      await page.waitForTimeout(180);
      if (!(await page.getByText("उपाय और मार्गदर्शन", { exact: true }).last().isVisible())) failures.push(size.name + " Hindi remedies screen title is not visible at the top");
      if (!(await page.getByText("अभी गणना करें →", { exact: true }).count())) failures.push(size.name + " Hindi remedies calculate action missing");
      await checkOverflow("remedies-feature");
      await page.screenshot({ path: path.join(output, size.name + "-remedies.png"), fullPage: true });
      await backHome();
    } else failures.push(size.name + " Hindi remedies card missing");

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
