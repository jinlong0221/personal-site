
const { chromium } = require(process.env.PW_PATH);
const path = require('path');

(async () => {
  const browser = await chromium.launch({
    executablePath: process.env.CHROME_PATH,
    args: ['--no-sandbox', '--disable-gpu'],
  });
  const out = {};
  for (const file of process.argv.slice(2)) {
    const page = await browser.newPage();
    const url = 'file://' + path.resolve(file);
    // 用 domcontentloaded 而不是 load：页面里有第三方统计脚本，
    // load 事件可能迟迟不触发（marvel.html 曾因此 30s 超时）。
    // auto-collapse.js 是 defer + DOMContentLoaded，domcontentloaded 后已执行。
    await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 20000 })
             .catch(() => {});
    // 等 auto-collapse.js（defer + DOMContentLoaded）跑完
    await page.waitForTimeout(400);
    out[file] = await page.evaluate(() => {
      function collect(board) {
        const bodySel = board.getAttribute('data-ac-body');
        let body = null;
        if (bodySel) {
          body = board.querySelector(bodySel);
          if (!body && board.matches(bodySel)) body = board;
        }
        if (!body) body = board;

        const itemSel = board.getAttribute('data-ac-items') || ':scope > *';
        const headSel = board.getAttribute('data-ac-head');
        let head = null;
        if (headSel) {
          head = board.querySelector(headSel);
          if (!head && board.previousElementSibling && board.previousElementSibling.matches(headSel)) {
            head = board.previousElementSibling;
          }
        }
        if (!head) head = board.firstElementChild;
        if (!head) head = board;

        const threshold = parseInt(board.getAttribute('data-ac-threshold') || '2', 10);
        const def = board.getAttribute('data-ac-default') || 'auto';
        const items = (itemSel === ':scope > *')
          ? Array.prototype.slice.call(body.children)
          : Array.prototype.slice.call(body.querySelectorAll(itemSel));
        const count = items.length;

        let collapsed;
        if (def === 'open') collapsed = false;
        else if (def === 'collapsed') collapsed = true;
        else collapsed = count > threshold;

        const skipAuto = (def === 'auto' && count <= threshold);
        const hasSummary = !!(head && head.closest && head.closest('summary'));
        const bodyEmpty = body.children.length === 0 && (body.innerText || '').trim().length === 0;
        const noHead = !head;
        return {
          count, def, threshold, collapsed, skipAuto, hasSummary, bodyEmpty, noHead,
          // JS 跑完后容器上的真实状态
          domState: board.getAttribute('data-ac-state'),
          hasToggle: !!head.querySelector('.lx-ac-toggle'),
        };
      }
      const boards = Array.prototype.slice.call(document.querySelectorAll('[data-ac]'));
      return boards.map(collect);
    });
    await page.close();
  }
  await browser.close();
  process.stdout.write(JSON.stringify(out));
})();
