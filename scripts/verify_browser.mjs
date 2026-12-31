// Optional real-browser smoke check. Uses Node built-ins and installed Edge/Chrome.
// Run against the isolated deployment via verify_deployment.py --browser.
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { existsSync } from 'node:fs';
import { mkdir, writeFile } from 'node:fs/promises';
import { createServer } from 'node:net';
import { resolve } from 'node:path';
import { randomUUID } from 'node:crypto';
import { setTimeout as delay } from 'node:timers/promises';

const base = process.env.LEDGER_BROWSER_BASE_URL;
const token = process.env.LEDGER_BROWSER_TOKEN;
assert(base && token, 'Use the isolated deployment verifier to supply a URL and token.');
const executable = process.env.LEDGER_BROWSER_EXECUTABLE || [
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  '/usr/bin/chromium', '/usr/bin/google-chrome',
].find(existsSync);
assert(executable, 'Set LEDGER_BROWSER_EXECUTABLE to installed Edge/Chrome.');
await mkdir('artifacts', { recursive: true });
const portServer = createServer();
await new Promise(resolve => portServer.listen(0, '127.0.0.1', resolve));
const port = portServer.address().port;
await new Promise(resolve => portServer.close(resolve));
const browser = spawn(executable, [
  '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
  `--remote-debugging-port=${port}`, '--remote-debugging-address=127.0.0.1',
  `--user-data-dir=${resolve('artifacts', 'browser-' + randomUUID())}`,
  '--window-size=1440,1000', base,
], { windowsHide: true, stdio: 'ignore' });

let websocket;
let sequence = 0;
const pending = new Map();
function command(method, params = {}) {
  const id = ++sequence;
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => { pending.delete(id); reject(new Error(`${method} timed out`)); }, 10000);
    pending.set(id, { resolve, reject, timer });
    websocket.send(JSON.stringify({ id, method, params }));
  });
}
async function evaluate(expression) {
  const result = await command('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
  assert(!result.exceptionDetails, 'Browser expression failed.');
  return result.result.value;
}
async function waitFor(expression, label, timeout = 240000) {
  const end = Date.now() + timeout;
  while (Date.now() < end) {
    if (await evaluate(expression)) return;
    await delay(500);
  }
  throw new Error(`Browser check timed out: ${label}`);
}
async function setInput(selector, value) {
  await evaluate(`(() => {
    const input = document.querySelector(${JSON.stringify(selector)});
    Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(input, ${JSON.stringify(value)});
    input.dispatchEvent(new Event('input', {bubbles: true}));
  })()`);
}
async function click(label) {
  await evaluate(`Array.from(document.querySelectorAll('button')).find(button => button.textContent.trim() === ${JSON.stringify(label)}).click()`);
}
async function ask(question) {
  await setInput('form input', question);
  await waitFor("!document.querySelector('form button').disabled", 'send enabled', 10000);
  await click('Send');
  await waitFor("Boolean(document.querySelector('.approval-actions'))", 'approval preview');
  assert.equal(await evaluate("Boolean(document.querySelector('.query-results'))"), false);
}

try {
  let pages;
  for (let attempt = 0; attempt < 40; attempt++) {
    try {
      pages = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
      if (pages.some(page => page.type === 'page')) break;
    } catch { /* Browser is still starting. */ }
    await delay(250);
  }
  const page = pages?.find(page => page.type === 'page');
  assert(page, 'Browser debugging endpoint did not start.');
  websocket = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((resolve, reject) => {
    websocket.addEventListener('open', resolve, { once: true });
    websocket.addEventListener('error', () => reject(new Error('Browser connection failed.')), { once: true });
  });
  websocket.addEventListener('message', event => {
    const response = JSON.parse(event.data);
    const item = pending.get(response.id);
    if (!item) return;
    clearTimeout(item.timer);
    pending.delete(response.id);
    if (response.error) item.reject(new Error('Browser protocol command failed.'));
    else item.resolve(response.result);
  });
  await waitFor("Boolean(document.querySelector('#token'))", 'React startup', 15000);
  await setInput('#token', token);
  await ask('How many customers do we have?');
  await click('Approve and run');
  await waitFor("Boolean(document.querySelector('.query-results td'))", 'result table');
  assert.equal(await evaluate("document.querySelector('.query-results td').textContent"), '5');
  assert.match(await evaluate("document.querySelector('.query-results .small').textContent"), /1 rows returned \| [\d.]+ ms/);
  const screenshot = await command('Page.captureScreenshot', { format: 'png' });
  await writeFile('artifacts/submission-browser-result.png', Buffer.from(screenshot.data, 'base64'));
  await evaluate("(() => { const select = document.querySelector('#preference'); select.value = 'paid_payments'; select.dispatchEvent(new Event('change', {bubbles: true})); })()");
  await waitFor("document.querySelector('.notice')?.textContent === 'Long-term preference saved.'", 'save preference');
  await command('Page.reload');
  await waitFor("Boolean(document.querySelector('#token'))", 'reload', 15000);
  await setInput('#token', token);
  await click('Load conversation');
  await waitFor("Boolean(document.querySelector('.query-results td'))", 'restore conversation');
  assert.equal(await evaluate("document.querySelector('.query-results td').textContent"), '5');
  assert.equal(await evaluate("document.querySelector('#preference').value"), 'paid_payments');
  const previous = await evaluate("document.querySelector('.thread-id').textContent");
  await click('+ New conversation');
  assert.notEqual(await evaluate("document.querySelector('.thread-id').textContent"), previous);
  assert.equal(await evaluate("Boolean(document.querySelector('.query-results'))"), false);
  assert.equal(await evaluate("document.querySelector('#preference').value"), 'paid_payments');
  await ask('What is the average product price?');
  await click('Reject');
  await waitFor("Array.from(document.querySelectorAll('.tag')).some(tag => tag.textContent === 'rejected')", 'SQL rejection');
  assert.equal(await evaluate("Boolean(document.querySelector('.query-results'))"), false);
  await click('Clear saved preference');
  await waitFor("document.querySelector('.notice')?.textContent === 'Saved preference removed.'", 'clear preference');
  console.log('Browser PASSED: SQL preview, approval, COUNT=5 table, restored history/preference, new conversation, rejection without results, preference removal.');
} finally {
  if (websocket?.readyState === WebSocket.OPEN) {
    try { await command('Browser.close'); } catch { /* Own browser may already have exited. */ }
    websocket.close();
  }
  browser.kill();
}
