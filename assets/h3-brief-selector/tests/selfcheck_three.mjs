// 自检：用真 Chrome 把三条 preset 逐个点出来 + 填原文 + 点「存到 exports」。
// 用法：bundled node tests/selfcheck_three.mjs  (cwd = h3-brief-selector)
import { spawn } from 'node:child_process';
import { mkdtempSync, writeFileSync, readFileSync, readdirSync, mkdirSync, copyFileSync, existsSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, basename } from 'node:path';

const CHROME = 'C:\\Users\\alcua\\AppData\\Local\\Google\\Chrome\\Application\\chrome.exe';
const URL = process.argv[2] || 'http://127.0.0.1:17321/';
const PORT = 9225;
const OUT = join(process.cwd(), '..', '自检交付-三份');
const EXPORTS = join(process.cwd(), 'exports');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const cases = [
  {
    id: '01', preset: '01 展览系（L2 · 单人）', title: '雨夜天台·展览系L2',
    content: '雨夜，卧室只开一盏床头灯。她洗完澡裹着浴巾站在镜前，慢慢松开浴巾，回头看向镜头。',
  },
  {
    id: '02', preset: '02 手忙系（L5 · 单人）', title: '午后书房·手忙系L5',
    content: '午后，书房百叶窗的光落在桌上。她穿一件宽大的男式衬衫坐在书桌边，手指顺着桌沿慢慢滑下去，呼吸越来越重。',
  },
  {
    id: '03', preset: '04 双人系（L6）', title: '酒店套房·双人系L6',
    content: '酒店套房的落地窗外是城市夜景。两个人贴得很近，她把他的手按在自己腰上，仰头吻了上去。',
  },
];

if (!existsSync(OUT)) mkdirSync(OUT, { recursive: true });
const before = new Set(readdirSync(EXPORTS));

const profile = mkdtempSync(join(tmpdir(), 'h3selfcheck-'));
const chrome = spawn(CHROME, [
  '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check', '--hide-scrollbars',
  `--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`, '--window-size=1600,1100', URL,
], { stdio: 'ignore' });

let ws; let seq = 0; const waits = new Map(); const exceptions = [];
function send(method, params = {}) {
  const id = ++seq; ws.send(JSON.stringify({ id, method, params }));
  return new Promise((res, rej) => waits.set(id, { res, rej }));
}
async function ev(expression) {
  const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.text);
  return r.result.value;
}
async function waitFor(pred, label, ms = 6000) {
  for (let i = 0; i < ms / 100; i++) {
    try { if (await ev(`!!(${pred})`)) return; } catch (_) {}
    await sleep(100);
  }
  throw new Error('timeout waiting: ' + label);
}
async function connect() {
  for (let i = 0; i < 100; i++) {
    try {
      const list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
      const page = list.find((x) => x.type === 'page' && x.url.includes('127.0.0.1'));
      if (page) {
        ws = new WebSocket(page.webSocketDebuggerUrl);
        await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
        ws.onmessage = (e) => {
          const m = JSON.parse(e.data);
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

const rows = [];
try {
  await connect();
  await send('Runtime.enable'); await send('Page.enable');
  await waitFor(`document.querySelector('#briefPre') && document.querySelector('#briefPre').textContent.length > 100`, 'initial render');

  for (const c of cases) {
    await ev('localStorage.clear(); true');
    await send('Page.navigate', { url: URL });
    await waitFor(`document.querySelector('#briefPre') && document.querySelector('#briefPre').textContent.length > 100`, 'reload '+c.id);
    await sleep(300);

    // 1) 在原文框里打字（input 事件 = 真人输入）
    await ev(`(() => { const t = document.querySelector('#content'); t.value = ${JSON.stringify(c.content)}; t.dispatchEvent(new Event('input', { bubbles: true })); return true; })()`);
    // 2) 真的点这张 preset 卡
    const clicked = await ev(`(() => { const b = [...document.querySelectorAll('.preset')].find(x => x.innerText.includes(${JSON.stringify(c.preset)})); if (!b) return false; b.click(); return true; })()`);
    if (!clicked) throw new Error('preset not found ' + c.preset);
    await waitFor(`document.querySelector('#scoreNum').textContent === '100'`, 'score 100 '+c.id);
    await sleep(300);

    // 3) 填片名
    await ev(`(() => { const i = document.querySelector('input[name="title"]'); i.value = ${JSON.stringify(c.title)}; i.dispatchEvent(new Event('input', { bubbles: true })); return true; })()`);
    await waitFor(`document.querySelector('#briefPre').textContent.includes(${JSON.stringify(c.title)})`, 'title '+c.id);

    const meta = JSON.parse(await ev(`JSON.stringify({score: document.querySelector('#scoreNum').textContent, chars: document.querySelector('#charCount').textContent, brief: document.querySelector('#briefPre').textContent, facts: document.querySelector('#facts').innerText})`));

    // 4) 真的点「存到 exports」
    await ev(`document.querySelector('#saveBtn').click(); true`);
    await waitFor(`!document.querySelector('#saved').hidden && document.querySelector('#saved').innerText.includes('已存入 exports')`, 'saved '+c.id);
    await sleep(300);
    const savedText = await ev(`document.querySelector('#toast').textContent + ' | ' + document.querySelector('#saved').innerText`);
    const after = readdirSync(EXPORTS).filter(f => f.endsWith('.txt'));
    const fresh = after.find(f => !before.has(f));
    if (!fresh) throw new Error('no new export file for ' + c.id);
    before.add(fresh);

    // 5) 截图（当前「就绪 100」的屏幕）
    const shot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false });
    const pngName = `${c.id}-${c.title}.png`;
    writeFileSync(join(OUT, pngName), Buffer.from(shot.data, 'base64'));

    const txtName = `${c.id}-${c.title}.txt`;
    copyFileSync(join(EXPORTS, fresh), join(OUT, txtName));
    const got = readFileSync(join(OUT, txtName), 'utf8');

    rows.push({ ...c, exported: fresh, txtName, pngName, score: meta.score, chars: meta.chars, savedText, briefLen: meta.brief.length, starts: got.slice(0, 80).replace(/\n/g, ' / ') });
    console.log('OK', c.id, c.title, '| score', meta.score, '| chars', meta.chars, '| export', fresh);
  }

  writeFileSync(join(OUT, '00-自检记录.json'), JSON.stringify(rows, null, 2));
  writeFileSync(join(OUT, '00-自检记录.md'),
    '# 三次自检交付记录\n\n' +
    '来源：无头 Chrome 真点页面（localStorage 清空 → 填原文 → 点 preset 卡 → 填片名 → 点「存到 exports」→ 截图）。\n\n' +
    rows.map(r => `## ${r.id} · ${r.title}\n- preset: ${r.preset}\n- 就绪度: ${r.score} · 字符数: ${r.chars}\n- 导出: ${r.exported}\n- 文件: ${r.txtName} / ${r.pngName}\n- 开头: ${r.starts}\n`).join('\n'));
  console.log('pages exceptions:', exceptions.length);
} catch (e) {
  console.error('FATAL', e.stack || e);
  process.exitCode = 1;
} finally {
  try { ws && ws.close(); } catch (_) {}
  try { chrome.kill(); } catch (_) {}
}
