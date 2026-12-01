// Fixed viewpoints (brief section 11): screenshot ~30 cities and 10 regions on every build and
// compare with the previous build by eye.
//
//   cd web && npx vite --port 5173 &      # serve the app
//   node scripts/viewpoints.mjs [out_dir] # default docs/reports/viewpoints/<date>
//
// Uses the Playwright that is installed system-wide.
import { createRequire } from "node:module";
import { mkdirSync } from "node:fs";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const VIEWS = [
  // cities: [name, zoom, lat, lon]
  ["london", 10.5, 51.51, -0.12], ["new-york", 10.5, 40.73, -73.95], ["los-angeles", 10, 34.03, -118.25], ["chicago", 10.5, 41.85, -87.68],
  ["houston", 10, 29.76, -95.37], ["toronto", 10.5, 43.70, -79.40], ["mexico-city", 10, 19.40, -99.13], ["sao-paulo", 10, -23.55, -46.63],
  ["rio", 10.5, -22.90, -43.25], ["bogota", 10.5, 4.65, -74.10], ["lima", 10, -12.05, -77.04], ["johannesburg", 10, -26.20, 28.05],
  ["cape-town", 10, -33.95, 18.55], ["lagos", 10.5, 6.52, 3.38], ["nairobi", 10.5, -1.29, 36.82], ["addis-ababa", 10.5, 9.01, 38.75],
  ["cairo", 10, 30.05, 31.25], ["istanbul", 10, 41.02, 28.98], ["tehran", 10, 35.70, 51.40], ["karachi", 10, 24.88, 67.05],
  ["mumbai", 10.5, 19.07, 72.88], ["delhi", 10, 28.62, 77.20], ["dhaka", 10.5, 23.78, 90.40], ["bangkok", 10, 13.75, 100.50],
  ["jakarta", 10, -6.20, 106.82], ["manila", 10.5, 14.60, 120.98], ["shanghai", 10, 31.23, 121.47], ["beijing", 10, 39.90, 116.40],
  ["tokyo", 10, 35.68, 139.75], ["moscow", 10, 55.75, 37.62], ["sydney", 10, -33.87, 151.10],
  // regions
  ["r-quebec-line", 6.5, 46.5, -73.5], ["r-transylvania", 7, 46.5, 24.5], ["r-kurdistan", 5.5, 37.0, 42.5], ["r-punjab", 6, 31.0, 74.0],
  ["r-horn", 5, 6.0, 42.0], ["r-sahel-nigeria", 5.5, 12.5, 8.0], ["r-andes", 5, -15.0, -70.0], ["r-us-southwest", 5, 33.0, -108.0],
  ["r-malaysia", 6, 3.5, 102.0], ["r-yunnan-myanmar", 5.5, 23.0, 99.5],
];

const out = process.argv[2] ?? `data/viewpoints/${new Date().toISOString().slice(0, 10)}`;   // large; not committed
mkdirSync(out, { recursive: true });
const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
const page = await browser.newPage({ viewport: { width: 1000, height: 700 }, deviceScaleFactor: 1 });
const errors = [];
page.on("pageerror", e => errors.push(e.message));
for (const [name, z, lat, lon] of VIEWS) {
  await page.goto(`http://localhost:5173/#map=${z}/${lat}/${lon}`);
  await page.waitForTimeout(4500);
  await page.screenshot({ path: `${out}/${name}.png` });
  process.stdout.write(`${name} `);
}
console.log(`\n${VIEWS.length} viewpoints -> ${out}${errors.length ? `\nerrors: ${errors.slice(0, 5).join("; ")}` : ""}`);
await browser.close();
