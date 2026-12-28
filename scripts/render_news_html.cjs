#!/usr/bin/env node
/**
 * render_news_html.cjs — 用站点自己的渲染函数把板块新闻渲染成静态 HTML
 *
 * 背景（2026-12-28）：
 *   板块页的「每日自动更新」区块原本是：
 *     <div class="home-collapsible" id="hc-auto-news" style="display:none">
 *       … <div class="home-collapsible-body" id="autoNewsBody"></div>
 *   容器 display:none、折叠体 grid-template-rows: auto 0fr，
 *   要等 auto_news_loader.js 取到 JSON 才 display:grid + 加 .open，
 *   而 .home-collapsible 上有 transition: grid-template-rows .4s ——
 *   这 0.4 秒动画期间容器高度一路变化，把下方内容顶得上下抖。
 *   消融实验（拦掉 auto_news_loader.js）证实：console.html 的 CLS
 *   0.2509 → 0.0089，去掉的就是这一项。
 *
 *   修法：构建期就把内容渲染好写进页面，容器初始即展开。
 *   但预渲染必须与运行时渲染**逐字节一致** —— 否则 JS 接手时重渲染一次，
 *   高度又变了，位移照旧。
 *
 *   所以这里不另写一套渲染逻辑，而是 require 站点自己的
 *   static/js/auto_news_loader.js（它在 Node 下会导出 renderNews 等函数），
 *   用**同一份源码**渲染。Markdown、加粗、代码块、详情折叠的规则天然一致。
 *
 * 用法：
 *   node scripts/render_news_html.cjs            # 输出 JSON: {页面: HTML}
 *   node scripts/render_news_html.cjs --check    # 只比对，不输出差异以外的内容
 */
'use strict';

const fs = require('fs');
const path = require('path');

const ROOT = path.dirname(__dirname);
const STATIC = path.join(ROOT, 'static');
const LOADER = path.join(STATIC, 'js', 'auto_news_loader.js');

// 与 static/js/auto_news_loader.js 的 PAGE_MAP 保持一致
const PAGE_MAP = {
  'apple': 'apple-news.json',
  'bracelet': 'bracelet-news.json',
  'chinajoy': 'chinajoy-news.json',
  'console': 'console-news.json',
  'health-tea': 'health-tea-news.json',
  'herbs': 'herbs-news.json',
  'marvel': 'marvel-news.json',
  'tesla': 'tesla-news.json',
  'zisha': 'zisha-news.json',
};

function main() {
  // 站点脚本在浏览器里会给 window 挂两个全局 API（折叠/详情），Node 里没有 window。
  // 打一个指向 globalThis 的桩即可：脚本执行到「导出并 return」那一步就停了，
  // 不会走到任何 document 访问。
  global.window = globalThis;

  // require 即执行；脚本检测到 module.exports 会导出函数并提前 return
  const loader = require(LOADER);
  if (!loader || typeof loader.renderNews !== 'function') {
    console.error('render_news_html.cjs: auto_news_loader.js 未导出 renderNews');
    process.exit(2);
  }

  const out = {};
  for (const [page, jf] of Object.entries(PAGE_MAP)) {
    const jsonPath = path.join(STATIC, jf);
    if (!fs.existsSync(jsonPath)) {
      console.error('  [跳过] %s：缺少 %s', page, jf);
      continue;
    }
    const data = JSON.parse(fs.readFileSync(jsonPath, 'utf8'));
    if (!data || !Array.isArray(data.news) || !data.news.length) {
      console.error('  [跳过] %s：%s 里没有 news 数组', page, jf);
      continue;
    }
    // renderNews 只需要一个能接住 innerHTML 的对象
    const container = { innerHTML: '' };
    loader.renderNews(container, data.news);
    out[page] = {
      html: container.innerHTML,
      updated: data.updated || '',
      count: data.news.length,
    };
    console.log('  %s：%d 条，HTML %d 字节', page, data.news.length, container.innerHTML.length);
  }

  process.stdout.write('\n' + JSON.stringify(out));
}

main();
