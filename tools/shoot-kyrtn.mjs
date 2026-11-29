// Takes an iPhone-sized (440x956 @3x) screenshot of Kyrtn's public demo program for the home page.
// Usage: node tools/shoot-kyrtn.mjs   (writes tools/shots/kyrtn-program.png; needs Google Chrome)
import { spawn } from "node:child_process";
import { writeFileSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
const URL = process.argv[2] || "https://kyrtn.com/productions/awkine";
const SCROLL = Number(process.argv[3] || 0);
const OUT = join(dirname(fileURLToPath(import.meta.url)), "shots/kyrtn-program.png");
const chrome = spawn("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  ["--headless=new", "--remote-debugging-port=9333", "--hide-scrollbars", `--user-data-dir=${mkdtempSync(join(tmpdir(), "shot-"))}`, "about:blank"], { stdio: "ignore" });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let targets; for (let i = 0; i < 40 && !targets; i++) { await sleep(250); try { targets = await (await fetch("http://127.0.0.1:9333/json")).json(); } catch {} }
const ws = new WebSocket(targets.find(t => t.type === "page").webSocketDebuggerUrl);
await new Promise(r => ws.onopen = r);
let id = 0; const wait = {};
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && wait[m.id]) wait[m.id](m.result); };
const send = (method, params = {}) => new Promise(r => { wait[++id] = r; ws.send(JSON.stringify({ id, method, params })); });
await send("Emulation.setDeviceMetricsOverride", { width: 440, height: 956, deviceScaleFactor: 3, mobile: true });
await send("Emulation.setUserAgentOverride", { userAgent: "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1" });
await send("Emulation.setTouchEmulationEnabled", { enabled: true, maxTouchPoints: 5 });
await send("Page.enable");
await send("Page.navigate", { url: URL });
await sleep(6000);
for (const type of ["touchStart", "touchEnd"]) await send("Input.dispatchTouchEvent", { type, touchPoints: type === "touchEnd" ? [] : [{ x: 220, y: 700 }] });
for (const type of ["mousePressed", "mouseReleased"]) await send("Input.dispatchMouseEvent", { type, x: 220, y: 700, button: "left", clickCount: 1 });
await sleep(2500);
if (SCROLL) { await send("Runtime.evaluate", { expression: `scrollTo(0, ${SCROLL})` }); await sleep(1500); }
const { data } = await send("Page.captureScreenshot", { format: "png" });
writeFileSync(OUT, Buffer.from(data, "base64")); console.log("wrote", OUT);
ws.close(); chrome.kill();
