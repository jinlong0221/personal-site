/**
 * tag.js — 标签索引页逻辑（零依赖，读 /data/content-index.json）
 *  - /tags.html             → 可视化标签云 / 分组索引，支持本地筛选
 *  - /tag.html?tag=标签名   → 列出打上该标签的全部文章（保留旧参数兼容）
 *  - 卡片上的标签与结果页标签均为可点击链接
 */
(function () {
  var INDEX = '/data/content-index.json';
  var data = [];

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  function tagURL(t) { return "/tag.html?tag=" + encodeURIComponent(t); }

  function load(cb) {
    fetch(INDEX)
      .then(function (r) { if (!r.ok) throw 0; return r.json(); })
      .then(function (d) { data = d || []; cb(); })
      .catch(function () { data = []; cb(); });
  }

  function cardHTML(x) {
    var tags = (x.tags || []).map(function (t) {
      return '<a class="fs-tag" href="' + esc(tagURL(t)) + '">' + esc(t) + "</a>";
    }).join("");
    return '<a class="filter-card ui-card" href="' + esc(x.url) + '">' +
      '<div class="fc-top"><span class="fc-cat">' + esc(x.category) + "</span>" +
      (x.updated ? '<span class="fc-date">🕓 ' + esc(x.updated) + "</span>" : "") + "</div>" +
      '<div class="fc-title">' + esc(x.title) + "</div>" +
      (x.desc ? '<div class="fc-desc">' + esc(x.desc) + "</div>" : "") +
      (tags ? '<div class="fc-tags">' + tags + "</div>" : "") +
      "</a>";
  }

  /* 标签文章页：保留 ?tag= 兼容，并给一个清晰的返回入口 */
  function renderTagPage() {
    var el = document.getElementById("tagResults");
    if (!el) return false;
    var m = location.search.match(/[?&]tag=([^&]*)/);
    var tag = m ? decodeURIComponent(m[1]) : "";
    var titleEl = document.getElementById("tagTitle");
    var back = '<a class="lx-tag-back" href="/tags.html">← 返回标签索引</a>';

    if (!tag) {
      el.innerHTML = back + '<div class="fs-empty">请在网址后加 <code>?tag=标签名</code>，或从 <a href="/tags.html">标签聚合页</a> 选择一个标签。</div>';
      return true;
    }
    if (titleEl) titleEl.textContent = "标签：" + tag;
    document.title = "标签：" + tag + "｜龙兄知识库";

    var list = data
      .filter(function (x) { return (x.tags || []).indexOf(tag) > -1; })
      .sort(function (a, b) { return (b.updated || "").localeCompare(a.updated || ""); });

    if (!list.length) {
      el.innerHTML = back + '<div class="fs-empty">暂无打上「' + esc(tag) + '」标签的文章。</div>';
      return true;
    }
    el.innerHTML = back + '<div class="fs-count">共 ' + list.length + " 篇</div>" + list.map(cardHTML).join("");
    return true;
  }

  /* 标签索引页：按文章类目分组，标签按热度分档，输入框即时筛选 */
  function renderCloud() {
    var el = document.getElementById("tagCloud");
    if (!el) return;

    var map = {};
    data.forEach(function (x) {
      (x.tags || []).forEach(function (t) {
        var item = map[t] || (map[t] = { count: 0, cats: {} });
        item.count += 1;
        var c = x.category || "未分类";
        item.cats[c] = (item.cats[c] || 0) + 1;
      });
    });

    var names = Object.keys(map);
    if (!names.length) {
      el.innerHTML = '<div class="lx-tag-empty">还没有文章打标签，去文章里加 <code>&lt;meta name="article-tags"&gt;</code> 即可。</div>';
      return;
    }

    var groups = {};
    names.forEach(function (t) {
      var best = "未分类", bestN = -1;
      Object.keys(map[t].cats).forEach(function (c) {
        if (map[t].cats[c] > bestN) { bestN = map[t].cats[c]; best = c; }
      });
      (groups[best] || (groups[best] = [])).push(t);
    });

    var groupHTML = Object.keys(groups).sort().map(function (cat) {
      var tags = groups[cat].sort(function (a, b) {
        return map[b].count - map[a].count || a.localeCompare(b, "zh");
      });
      var chips = tags.map(function (t) {
        var size = map[t].count >= 4 ? "lx-tag-size-3" : (map[t].count >= 2 ? "lx-tag-size-2" : "");
        return '<a class="tag-cloud-item ' + size + '" href="' + esc(tagURL(t)) +
          '" data-tag="' + esc(t) + '">' + esc(t) +
          '<span class="tci-count">' + map[t].count + "</span></a>";
      }).join("");
      return '<section class="lx-tag-group"><h3>' + esc(cat) +
        '<span class="lx-tag-group-count">' + tags.length + "</span></h3>" +
        '<div class="lx-tag-row">' + chips + "</div></section>";
    }).join("");

    el.innerHTML =
      '<div class="lx-tag-tools">' +
        '<label class="lx-tag-search"><span>筛选标签</span>' +
        '<input id="lxTagFilter" type="search" placeholder="输入标签名" autocomplete="off" aria-label="筛选标签">' +
        "</label>" +
        '<span class="lx-tag-summary">共 ' + names.length + " 个标签 · " + data.length + " 篇文章</span>" +
      "</div>" +
      '<div class="lx-tag-cloud">' + groupHTML + "</div>" +
      '<div class="lx-tag-empty ui-hidden" id="lxTagEmpty">没有匹配的标签</div>';

    var input = document.getElementById("lxTagFilter");
    var empty = document.getElementById("lxTagEmpty");
    input.addEventListener("input", function () {
      var q = input.value.trim().toLowerCase();
      var visible = 0;
      var chips = el.querySelectorAll(".tag-cloud-item");
      for (var i = 0; i < chips.length; i++) {
        var hit = !q || (chips[i].getAttribute("data-tag") || "").toLowerCase().indexOf(q) > -1;
        chips[i].classList.toggle("ui-hidden", !hit);
        if (hit) visible += 1;
      }
      var groups = el.querySelectorAll(".lx-tag-group");
      for (var j = 0; j < groups.length; j++) {
        var any = groups[j].querySelector(".tag-cloud-item:not(.ui-hidden)");
        groups[j].classList.toggle("ui-hidden", !any);
      }
      empty.classList.toggle("ui-hidden", visible > 0);
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    load(function () {
      if (renderTagPage()) return;
      renderCloud();
    });
  });
})();
