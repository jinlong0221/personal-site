/* _browser.js — 浏览器驱动与浏览器本体的「在哪里」探测（2026-12-28）
 *
 * 为什么单独抽一个文件：预渲染（prebuild_dynamic.py）和全站性能审计
 * （audit_cls.py）都要起真浏览器，两边各写一份探测逻辑必然会漂。
 * 这里是唯一事实源。
 *
 * 两条独立的探测线：
 *   ① 驱动（Playwright）：本地是 npx 缓存里那份；CI 里是 npm install 装上的
 *      node_modules/playwright(-core)。**只驱动已装好的浏览器，不下载浏览器**，
 *      否则 CI 每次跑都要拉 100MB+ 的 Chromium。
 *   ② 浏览器本体（Chrome/Chromium）：本地是 Chrome.app；CI 的 ubuntu-latest
 *      镜像预装 google-chrome。
 *
 * 探测不到时返回 null —— 调用方必须把它当作「降级」而不是「失败」：
 * 龙兄原话「所有按照时间节点更新的，千万不能有网站改动，就有出错的可能」，
 * 任何新守卫都不能让每天的自动部署停摆。
 */
'use strict';

const fs = require('fs');

const PW_CANDIDATES = [
  process.env.PW_PATH,
  'playwright',
  'playwright-core',
  '/Users/chenjinlong/.npm/_npx/e41f203b7505f1fb/node_modules/playwright',
].filter(Boolean);

const CHROME_CANDIDATES = [
  process.env.CHROME_PATH,
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/usr/bin/google-chrome',
  '/usr/bin/google-chrome-stable',
  '/usr/bin/chromium',
  '/usr/bin/chromium-browser',
  '/snap/bin/chromium',
].filter(Boolean);

function loadPW() {
  for (const p of PW_CANDIDATES) {
    try {
      return require(p);
    } catch (e) { /* 试下一个 */ }
  }
  return null;
}

function findChrome() {
  for (const c of CHROME_CANDIDATES) {
    try {
      if (fs.existsSync(c)) return c;
    } catch (e) { /* 忽略 */ }
  }
  return null;
}

/**
 * 启动浏览器；驱动或浏览器缺失时返回 { ok:false, reason } 而不是抛异常。
 * 缺浏览器是「这台机器没装」，不是「代码坏了」——调用方据此优雅降级。
 */
async function launch(pw) {
  const p = pw || loadPW();
  if (!p) return { ok: false, reason: 'no-playwright' };
  const exe = findChrome();
  if (!exe) return { ok: false, reason: 'no-chrome' };
  try {
    const browser = await p.chromium.launch({
      executablePath: exe,
      args: ['--no-sandbox', '--disable-gpu'],
    });
    return { ok: true, browser };
  } catch (e) {
    return { ok: false, reason: 'launch-failed', detail: String(e).slice(0, 300) };
  }
}

module.exports = { loadPW, findChrome, launch };
