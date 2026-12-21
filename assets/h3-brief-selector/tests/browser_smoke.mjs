// H3 限制级 Brief 选择器 — headless Chrome CDP 冒烟：真的点一下控件，看预览有没有跟着变。
// 用 bundled Node (>=22，自带 WebSocket) 跑：node tests/browser_smoke.mjs
import { spawn } from 'node:child_process';
import { mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const CHROME = 'C:\\Users\\alcua\\AppData\\Local\\Google\\Chrome\\Application\\chrome.exe';
const URL = process.argv[2] || 'http://127.0.0.1:17321/';
const PORT = 9223;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const profile = mkdtempSync(join(tmpdir(), 'h3bs-cdp-'));
const chrome = spawn(CHROME, [
  '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check', '--hide-scrollbars',
  `--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`, '--window-size=1600,1100', URL,
], { stdio: 'ignore' });

let ws;
let seq = 0;
const waits = new Map();
const exceptions = [];

async function connect() {
  for (let i = 0; i < 100; i++) {
    try {
      const list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
      const page = list.find((x) => x.type === 'page' && x.url.includes('127.0.0.1'));
      if (page) {
        ws = new WebSocket(page.webSocketDebuggerUrl);
        await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
        ws.onmessage = (ev) => {
          const m = JSON.parse(ev.data);
          if (m.id && waits.has(m.id)) { const { res, rej } = waits.get(m.id); waits.delete(m.id); m.error ? rej(new Error(JSON.stringify(m.error))) : res(m.result); }
          if (m.method === 'Runtime.exceptionThrown') exceptions.push(m.params.exceptionDetails.text);
        };
        return;
      }
    } catch (_) {}
    await sleep(200);
  }
  throw new Error('no CDP page');
}
function send(method, params = {}) {
  const id = ++seq;
  ws.send(JSON.stringify({ id, method, params }));
  return new Promise((res, rej) => waits.set(id, { res, rej }));
}
async function ev(expression) {
  const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.text);
  return r.result.value;
}
async function waitFor(pred, label, ms = 4000) {
  for (let i = 0; i < ms / 100; i++) { if (await ev(`!!(${pred})`)) return; await sleep(100); }
  throw new Error('timeout waiting: ' + label);
}
const results = [];
function check(name, ok, extra = '') { results.push({ name, ok, extra }); console.log((ok ? 'PASS' : 'FAIL') + '  ' + name + (extra ? ' — ' + extra : '')); }

try {
  await connect();
  await send('Runtime.enable'); await send('Page.enable');
  await waitFor(`document.querySelector('#briefPre') && document.querySelector('#briefPre').textContent.length > 100`, 'initial compose');

  check('initial score 45', (await ev(`document.querySelector('#scoreNum').textContent`)) === '45');
  check('combo count shown', (await ev(`document.querySelector('#comboCount').textContent`)) === '4,295,475,223,621,820,338,547,220,480,000,000');
  check('groups rendered', (await ev(`document.querySelectorAll('.group').length`)) > 10, String(await ev(`document.querySelectorAll('.group').length`)));
  check('select controls 17', (await ev(`document.querySelectorAll('select.select-input').length`)) === 17, String(await ev(`document.querySelectorAll('select.select-input').length`)));
  check('default heat L5 in brief', await ev(`document.querySelector('#briefPre').textContent.includes('【强度】L5')`));
  check('step nav 6 links', (await ev(`document.querySelectorAll('.step-link').length`)) === 6);
  check('preset 7 buttons', (await ev(`document.querySelectorAll('.preset').length`)) === 7);

  await ev(`(() => { const t = document.querySelector('#content'); t.value = '雨夜，天台。她攥着那封信，转身要走；他追上去，在楼梯口拉住她的手。'; t.dispatchEvent(new Event('input', { bubbles: true })); return true; })()`);
  await waitFor(`document.querySelector('#scoreNum').textContent === '100'`, 'score after content');
  check('content -> score 100', true);
  check('brief contains source', (await ev(`document.querySelector('#briefPre').textContent.includes('雨夜，天台。')`)));
  check('char count > 0', Number(await ev(`document.querySelector('#charCount').textContent.replace(/,/g,'')`)) > 500);

  await ev(`(() => { const s = document.querySelector('select[name="play"]'); s.value = 'play05'; s.dispatchEvent(new Event('change', { bubbles: true })); return true; })()`);
  await waitFor(`document.querySelector('#briefPre').textContent.includes('【主玩法】')`, 'select play reaches brief');
  check('select play reaches brief', true);

  await ev(`[...document.querySelectorAll('.preset')].find(b => b.textContent.includes('01 展览系')).click()`);
  await waitFor(`document.querySelector('#briefPre').textContent.includes('室内私密场景')`, 'exhibit preset');
  check('preset click applies exhibit', true);
  check('preset active mark', (await ev(`document.querySelectorAll('.preset.is-active').length`)) === 1);

  await ev(`document.querySelector('input[name="music"][value="has"]').click()`);
  await waitFor(`!document.querySelector('#musicNoteWrap').hidden`, 'music note visible');
  check('music has reveals note', true);

  await ev(`document.querySelector('input[name="inputMode"][value="I2VA"]').click()`);
  await waitFor(`document.querySelector('#issues').textContent.includes('素材')`, 'missing assets message');
  check('I2VA asks for assets', true);
  check('assets hint switched', (await ev(`document.querySelector('#assetsHint').textContent`)).includes('需要'));

  await ev(`(() => { const t = document.querySelector('textarea[name="assets"]'); t.value = '图1 = 首帧'; t.dispatchEvent(new Event('input', { bubbles: true })); return true; })()`);
  await waitFor(`document.querySelector('#scoreNum').textContent === '100'`, 'score after assets');
  check('assets -> score back to 100', true);

  await ev(`document.querySelector('#diceBtn').click()`);
  await sleep(500);
  check('dice did not crash', exceptions.length === 0, String(exceptions.length));

  const shot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
  writeFileSync('tests/shot-live.png', Buffer.from(shot.data, 'base64'));
  check('no page exceptions', exceptions.length === 0, exceptions.join(' | '));
} catch (e) {
  console.error('FATAL', e.stack || e);
  process.exitCode = 1;
} finally {
  try { ws && ws.close(); } catch (_) {}
  try { chrome.kill(); } catch (_) {}
}
const bad = results.filter((r) => !r.ok).length;
if (bad) process.exitCode = 1;
console.log(`\n${results.filter((r) => r.ok).length}/${results.length} browser checks passed`);
