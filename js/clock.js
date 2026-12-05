/**
 * clock.js — 龙兄知识库「时钟」板块
 * 四种表盘：指针 / 大数字 / 翻页 / 国风。
 * 农历、干支、节气算法与万年历（calendar.html）同源，纯前端、无依赖、无联网。
 * 数据表自万年历抽取，勿手改。
 */
var LUNAR_INFO = [
      0x04bd8,0x04ae0,0x0a570,0x054d5,0x0d260,0x0d950,0x16554,0x056a0,0x09ad0,0x055d2, //1900-1909
      0x04ae0,0x0a5b6,0x0a4d0,0x0d250,0x1d255,0x0b540,0x0d6a0,0x0ada2,0x095b0,0x14977, //1910-1919
      0x04970,0x0a4b0,0x0b4b5,0x06a50,0x06d40,0x1ab54,0x02b60,0x09570,0x052f2,0x04970, //1920-1929
      0x06566,0x0d4a0,0x0ea50,0x06e95,0x05ad0,0x02b60,0x186e3,0x092e0,0x1c8d7,0x0c950, //1930-1939
      0x0d4a0,0x1d8a6,0x0b550,0x056a0,0x1a5b4,0x025d0,0x092d0,0x0d2b2,0x0a950,0x0b557, //1940-1949
      0x06ca0,0x0b550,0x15355,0x04da0,0x0a5b0,0x14573,0x052b0,0x0a9a8,0x0e950,0x06aa0, //1950-1959
      0x0aea6,0x0ab50,0x04b60,0x0aae4,0x0a570,0x05260,0x0f263,0x0d950,0x05b57,0x056a0, //1960-1969
      0x096d0,0x04dd5,0x04ad0,0x0a4d0,0x0d4d4,0x0d250,0x0d558,0x0b540,0x0b6a0,0x195a6, //1970-1979
      0x095b0,0x049b0,0x0a974,0x0a4b0,0x0b27a,0x06a50,0x06d40,0x0af46,0x0ab60,0x09570, //1980-1989
      0x04af5,0x04970,0x064b0,0x074a3,0x0ea50,0x06b58,0x05ac0,0x0ab60,0x096d5,0x092e0, //1990-1999
      0x0c960,0x0d954,0x0d4a0,0x0da50,0x07552,0x056a0,0x0abb7,0x025d0,0x092d0,0x0cab5, //2000-2009
      0x0a950,0x0b4a0,0x0baa4,0x0ad50,0x055d9,0x04ba0,0x0a5b0,0x15176,0x052b0,0x0a930, //2010-2019
      0x07954,0x06aa0,0x0ad50,0x05b52,0x04b60,0x0a6e6,0x0a4e0,0x0d260,0x0ea65,0x0d530, //2020-2029
      0x05aa0,0x076a3,0x096d0,0x04afb,0x04ad0,0x0a4d0,0x1d0b6,0x0d250,0x0d520,0x0dd45, //2030-2039
      0x0b5a0,0x056d0,0x055b2,0x049b0,0x0a577,0x0a4b0,0x0aa50,0x1b255,0x06d20,0x0ada0, //2040-2049
      0x14b63,0x09370,0x049f8,0x04970,0x064b0,0x168a6,0x0ea50,0x06aa0,0x1a6c4,0x0aae0, //2050-2059
      0x092e0,0x0d2e3,0x0c960,0x0d557,0x0d4a0,0x0da50,0x05d55,0x056a0,0x0a6d0,0x055d4, //2060-2069
      0x052d0,0x0a9b8,0x0a950,0x0b4a0,0x0b6a6,0x0ad50,0x055a0,0x0aba4,0x0a5b0,0x052b0, //2070-2079
      0x0b273,0x06930,0x07337,0x06aa0,0x0ad50,0x14b55,0x04b60,0x0a570,0x054e4,0x0d160, //2080-2089
      0x0e968,0x0d520,0x0daa0,0x16aa6,0x056d0,0x04ae0,0x0a9d4,0x0a4d0,0x0d150,0x0f252, //2090-2099
    ];
var GAN = ['甲','乙','丙','丁','戊','己','庚','辛','壬','癸'];
var ZHI = ['子','丑','寅','卯','辰','巳','午','未','申','酉','戌','亥'];
var ANIMALS = ['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪'];
var LUNAR_MONTHS = ['正','二','三','四','五','六','七','八','九','十','冬','腊'];
var LUNAR_DAYS = ['初一','初二','初三','初四','初五','初六','初七','初八','初九','初十',
      '十一','十二','十三','十四','十五','十六','十七','十八','十九','二十',
      '廿一','廿二','廿三','廿四','廿五','廿六','廿七','廿八','廿九','三十'];
var SOLAR_TERMS = [
      '小寒','大寒','立春','雨水','惊蛰','春分','清明','谷雨',
      '立夏','小满','芒种','夏至','小暑','大暑','立秋','处暑',
      '白露','秋分','寒露','霜降','立冬','小雪','大雪','冬至'
    ];
var TERM_TABLE = {
      2020:[6,20,4,19,5,20,4,19,5,20,5,21,6,22,7,22,7,22,8,23,7,22,7,21],
      2021:[5,20,3,18,5,20,4,20,5,21,5,21,7,22,7,23,7,23,8,23,7,22,7,21],
      2022:[5,20,4,19,5,20,5,20,5,21,6,21,7,23,7,23,7,23,8,23,7,22,7,22],
      2023:[5,20,4,19,6,21,5,20,6,21,6,21,7,23,8,23,8,23,8,24,8,22,7,22],
      2024:[6,20,4,19,5,20,4,19,5,20,5,21,6,22,7,22,7,22,8,23,7,22,6,21],
      2025:[5,20,3,18,5,20,4,20,5,21,5,21,7,22,7,23,7,23,8,23,7,22,7,21],
      2026:[5,20,4,18,5,20,5,20,5,21,5,21,7,23,7,23,7,23,8,23,7,22,7,22],
      2027:[5,20,4,19,6,21,5,20,6,21,6,21,7,23,8,23,8,23,8,23,7,22,7,22],
      2028:[6,20,4,19,5,20,4,19,5,20,5,21,6,22,7,22,7,22,8,23,7,22,6,21],
      2029:[5,20,3,18,5,20,4,20,5,21,5,21,7,22,7,23,7,23,8,23,7,22,7,21],
      2030:[5,20,4,18,5,20,5,20,5,21,5,21,7,23,7,23,7,23,8,23,7,22,7,22],

      2031:[5,20,4,19,6,21,5,20,6,21,6,21,7,23,8,23,8,23,8,23,7,22,7,22],
      2032:[6,20,4,19,5,20,4,19,5,20,5,21,6,22,7,22,7,22,8,23,7,22,6,21],
      2033:[5,20,3,18,5,20,4,20,5,21,5,21,7,22,7,23,7,23,8,23,7,22,7,21],
      2034:[5,20,4,18,5,20,5,20,5,21,5,21,7,23,7,23,7,23,8,23,7,22,7,22],
      2035:[5,20,4,19,6,21,5,20,5,21,6,21,7,23,7,23,8,23,8,23,7,22,7,22],
      2036:[6,20,4,19,5,20,4,19,5,20,5,21,6,22,7,22,7,22,8,23,7,22,6,21],
      2037:[5,20,3,18,5,20,4,20,5,21,5,21,7,22,7,23,7,23,8,23,7,22,7,21],
      2038:[5,20,4,18,5,20,5,20,5,21,5,21,7,23,7,23,7,23,8,23,7,22,7,22],
      2039:[5,20,4,19,6,21,5,20,5,21,6,21,7,23,7,23,8,23,8,23,7,22,7,22],
      2040:[6,20,4,19,5,20,4,19,5,20,5,21,6,22,7,22,7,22,8,23,7,22,6,21],
      2041:[5,20,3,18,5,20,4,20,5,20,5,21,7,22,7,23,7,22,8,23,7,22,7,21],
      2042:[5,20,4,18,5,20,4,20,5,21,5,21,7,23,7,23,7,23,8,23,7,22,7,22],
      2043:[5,20,4,19,6,21,5,20,5,21,6,21,7,23,7,23,8,23,8,23,7,22,7,22],
      2044:[6,20,4,19,5,20,4,19,5,20,5,21,6,22,7,22,7,22,7,23,7,22,6,21],
      2045:[5,20,3,18,5,20,4,19,5,20,5,21,6,22,7,23,7,22,8,23,7,22,7,21],
      2046:[5,20,4,18,5,20,4,20,5,21,5,21,7,22,7,23,7,23,8,23,7,22,7,22],
      2047:[5,20,4,19,5,21,5,20,5,21,6,21,7,23,7,23,8,23,8,23,7,22,7,22],
      2048:[6,20,4,19,5,20,4,19,5,20,5,20,6,22,7,22,7,22,7,23,7,21,6,21],
      2049:[5,19,3,18,5,20,4,19,5,20,5,21,6,22,7,22,7,22,8,23,7,22,7,21],
      2050:[5,20,3,18,5,20,4,20,5,21,5,21,7,22,7,23,7,23,8,23,7,22,7,22],
      2051:[5,20,4,19,5,21,5,20,5,21,6,21,7,23,7,23,7,23,8,23,7,22,7,22],
      2052:[5,20,4,19,5,20,4,19,5,20,5,20,6,22,7,22,7,22,7,23,7,21,6,21],
      2053:[5,19,3,18,5,20,4,19,5,20,5,21,6,22,7,22,7,22,8,23,7,22,7,21],
      2054:[5,20,3,18,5,20,4,20,5,21,5,21,7,22,7,23,7,23,8,23,7,22,7,22],
      2055:[5,20,4,19,5,20,5,20,5,21,5,21,7,23,7,23,7,23,8,23,7,22,7,22],
      2056:[5,20,4,19,5,20,4,19,5,20,5,20,6,22,7,22,7,22,7,23,7,21,6,21],
      2057:[5,19,3,18,5,20,4,19,5,20,5,21,6,22,7,22,7,22,8,23,7,22,6,21],
      2058:[5,20,3,18,5,20,4,20,5,21,5,21,7,22,7,23,7,23,8,23,7,22,7,21],
      2059:[5,20,4,19,5,20,5,20,5,21,5,21,7,23,7,23,7,23,8,23,7,22,7,22],
      2060:[5,20,4,19,5,20,4,19,5,20,5,20,6,22,7,22,7,22,7,22,6,21,6,21],
      2061:[5,19,3,18,5,20,4,19,5,20,5,21,6,22,7,22,7,22,8,23,7,22,6,21],
      2062:[5,20,3,18,5,20,4,20,5,21,5,21,7,22,7,23,7,23,8,23,7,22,7,21],
      2063:[5,20,4,18,5,20,5,20,5,21,5,21,7,23,7,23,7,23,8,23,7,22,7,22],
      2064:[5,20,4,19,5,20,4,19,5,20,5,20,6,22,7,22,7,22,7,22,6,21,6,21],
      2065:[5,19,3,18,5,20,4,19,5,20,5,21,6,22,7,22,7,22,8,23,7,22,6,21],
      2066:[5,20,3,18,5,20,4,20,5,21,5,21,7,22,7,23,7,23,8,23,7,22,7,21],
      2067:[5,20,4,18,5,20,5,20,5,21,5,21,7,23,7,23,7,23,8,23,7,22,7,22],
      2068:[5,20,4,19,5,20,4,19,4,20,5,20,6,22,6,22,7,22,7,22,6,21,6,21],
      2069:[5,19,3,18,5,20,4,19,5,20,5,21,6,22,7,22,7,22,8,23,7,22,6,21],
      2070:[5,20,3,18,5,20,4,20,5,20,5,21,7,22,7,23,7,22,8,23,7,22,7,21],
      2071:[5,20,4,18,5,20,5,20,5,21,5,21,7,23,7,23,7,23,8,23,7,22,7,22],
      2072:[5,20,4,19,5,20,4,19,4,20,5,20,6,22,6,22,7,22,7,22,6,21,6,21],
      2073:[5,19,3,18,5,20,4,19,5,20,5,21,6,22,7,22,7,22,7,23,7,22,6,21],
      2074:[5,20,3,18,5,20,4,20,5,20,5,21,7,22,7,23,7,22,8,23,7,22,7,21],
      2075:[5,20,4,18,5,20,4,20,5,21,5,21,7,22,7,23,7,23,8,23,7,22,7,22],
      2076:[5,20,4,19,5,20,4,19,4,20,5,20,6,22,6,22,7,22,7,22,6,21,6,21],
      2077:[5,19,3,18,5,20,4,19,5,20,5,21,6,22,7,22,7,22,7,23,7,22,6,21],
      2078:[5,20,3,18,5,20,4,19,5,20,5,21,6,22,7,23,7,22,8,23,7,22,7,21],
      2079:[5,20,4,18,5,20,4,20,5,21,5,21,7,22,7,23,7,23,8,23,7,22,7,22],
      2080:[5,20,4,19,5,20,4,19,4,20,5,20,6,22,6,22,7,22,7,22,6,21,6,21],
      2081:[5,19,3,18,5,20,4,19,5,20,5,20,6,22,7,22,7,22,7,23,7,21,6,21],
      2082:[5,19,3,18,5,20,4,19,5,20,5,21,6,22,7,22,7,22,8,23,7,22,7,21],
      2083:[5,20,3,18,5,20,4,20,5,21,5,21,7,22,7,23,7,23,8,23,7,22,7,22],
      2084:[5,20,4,19,4,19,4,19,4,20,5,20,6,22,6,22,6,22,7,22,6,21,6,21],
      2085:[4,19,3,18,5,20,4,19,5,20,5,20,6,22,7,22,7,22,7,23,7,21,6,21],
      2086:[5,19,3,18,5,20,4,19,5,20,5,21,6,22,7,22,7,22,8,23,7,22,7,21],
      2087:[5,20,3,18,5,20,4,20,5,21,5,21,7,22,7,23,7,23,8,23,7,22,7,22],
      2088:[5,20,4,19,4,19,4,19,4,20,4,20,6,22,6,22,6,22,7,22,6,21,6,21],
      2089:[4,19,3,18,5,20,4,19,5,20,5,20,6,22,7,22,7,22,7,23,7,21,6,21],
      2090:[5,19,3,18,5,20,4,19,5,20,5,21,6,22,7,22,7,22,8,23,7,22,6,21],
      2091:[5,20,3,18,5,20,4,20,5,21,5,21,7,22,7,23,7,23,8,23,7,22,7,21],
      2092:[5,20,4,19,4,19,4,19,4,20,4,20,6,22,6,22,6,22,7,22,6,21,6,21],
      2093:[4,19,3,18,5,20,4,19,5,20,5,20,6,22,7,22,7,22,7,22,6,21,6,21],
      2094:[5,19,3,18,5,20,4,19,5,20,5,21,6,22,7,22,7,22,8,23,7,22,6,21],
      2095:[5,20,3,18,5,20,4,20,5,21,5,21,7,22,7,23,7,23,8,23,7,22,7,21],
      2096:[5,20,4,18,4,19,4,19,4,20,4,20,6,22,6,22,6,22,7,22,6,21,6,21],
      2097:[4,19,3,18,5,20,4,19,4,20,5,20,6,22,6,22,7,22,7,22,6,21,6,21],
      2098:[5,19,3,18,5,20,4,19,5,20,5,21,6,22,7,22,7,22,8,23,7,22,6,21],
      2099:[5,20,3,18,5,20,4,20,5,21,5,21,7,22,7,23,7,23,8,23,7,22,7,21],
    };
(function () {
  'use strict';

  // ===== 星期 / 时辰 =====
  var WEEK = ['星期日', '星期一', '星期二', '星期三', '星期四', '星期五', '星期六'];
  var SHICHEN = ['子时', '丑时', '寅时', '卯时', '辰时', '巳时', '午时', '未时', '申时', '酉时', '戌时', '亥时'];
  var STYLE_KEY = 'lx_clock_style';

  // ===== 农历计算（与万年历同源） =====
  function lunarYearDays(y) {
    var sum = 348, i;
    for (i = 0x8000; i > 0x8; i >>= 1) { sum += (LUNAR_INFO[y - 1900] & i) ? 1 : 0; }
    return sum + leapDays(y);
  }
  function leapMonth(y) { return LUNAR_INFO[y - 1900] & 0xf; }
  function leapDays(y) { return leapMonth(y) ? ((LUNAR_INFO[y - 1900] & 0x10000) ? 30 : 29) : 0; }
  function monthDays(y, m) { return LUNAR_INFO[y - 1900] & (0x10000 >> m) ? 30 : 29; }

  function solar2lunar(y, m, d) {
    if (y === 1900 && m === 1 && d >= 1 && d <= 30) {
      return { year: 1899, month: 12, day: d, isLeap: false };
    }
    var baseDate = new Date(Date.UTC(1900, 0, 31, 4, 0, 0));
    var objDate = new Date(Date.UTC(y, m - 1, d, 4, 0, 0));
    var offset = Math.floor((objDate - baseDate) / 86400000);
    var i, temp = 0, ly;
    for (i = 1900; i < 2101 && offset > 0; i++) {
      temp = lunarYearDays(i);
      offset -= temp;
    }
    if (offset < 0) { offset += temp; i--; }
    ly = i;
    var leap = leapMonth(i);
    var isLeap = false;
    for (i = 1; i < 13 && offset > 0; i++) {
      if (leap > 0 && i === leap + 1 && !isLeap) {
        --i; isLeap = true; temp = leapDays(ly);
      } else {
        temp = monthDays(ly, i);
      }
      if (isLeap && i === leap + 1) isLeap = false;
      offset -= temp;
    }
    if (offset === 0 && leap > 0 && i === leap + 1) {
      if (isLeap) { isLeap = false; } else { isLeap = true; --i; }
    }
    if (offset < 0) { offset += temp; --i; }
    return { year: ly, month: i, day: offset + 1, isLeap: isLeap };
  }

  function getSolarTerm(y, m, d) {
    var terms = TERM_TABLE[y];
    if (!terms) return null;
    var idx = (m - 1) * 2;
    if (d === terms[idx]) return SOLAR_TERMS[idx];
    if (d === terms[idx + 1]) return SOLAR_TERMS[idx + 1];
    return null;
  }

  function lunarText(y, m, d) {
    var L = solar2lunar(y, m, d);
    var monthStr = (L.isLeap ? '闰' : '') + LUNAR_MONTHS[L.month - 1] + '月';
    var dayStr = LUNAR_DAYS[L.day - 1];
    var gzYear = GAN[(L.year - 4) % 10] + ZHI[(L.year - 4) % 12];
    var animal = ANIMALS[(L.year - 4) % 12];
    var term = getSolarTerm(y, m, d);
    var parts = ['农历 ' + monthStr + dayStr, gzYear + '年 · ' + animal];
    if (term) parts.push('今日' + term);
    return parts.join('　·　');
  }

  // ===== 工具 =====
  function pad(n) { return n < 10 ? '0' + n : '' + n; }
  function $(id) { return document.getElementById(id); }

  // ===== 各样式渲染 =====
  var last = { h: -1, m: -1, s: -1 };
  var flipTimers = {};

  function renderAnalog(now) {
    var h = now.getHours() % 12, m = now.getMinutes(), s = now.getSeconds(), ms = now.getMilliseconds();
    var secDeg = (s + ms / 1000) * 6;
    var minDeg = (m + s / 60) * 6;
    var hourDeg = (h + m / 60) * 6;
    $('aSec').setAttribute('transform', 'rotate(' + secDeg + ' 200 200)');
    $('aMin').setAttribute('transform', 'rotate(' + minDeg + ' 200 200)');
    $('aHour').setAttribute('transform', 'rotate(' + hourDeg + ' 200 200)');
    $('aDigital').textContent = pad(now.getHours()) + ':' + pad(m) + ':' + pad(s);
  }

  // ===== 翻页咔哒声（Web Audio 合成，不加载音频文件）=====
  var audioCtx = null;
  function getAudio() {
    if (audioCtx) return audioCtx;
    try {
      var AC = window.AudioContext || window.webkitAudioContext;
      if (AC) audioCtx = new AC();
    } catch (e) { audioCtx = null; }
    return audioCtx;
  }
  function unlockAudio() {
    var ctx = getAudio();
    if (ctx && ctx.state === 'suspended') { try { ctx.resume(); } catch (e) {} }
  }
  // 浏览器要求先有用户手势才允许出声；首次点击/按键时解锁，之后每秒可自动播放
  document.addEventListener('pointerdown', unlockAudio, { passive: true });
  document.addEventListener('keydown', unlockAudio);
  function playClack() {
    var ctx = getAudio();
    if (!ctx || ctx.state !== 'running') return;
    try {
      var t = ctx.currentTime;
      // 极短噪声脉冲 + 带通滤波 = 机械「咔哒」
      var len = Math.floor(ctx.sampleRate * 0.05);
      var buf = ctx.createBuffer(1, len, ctx.sampleRate);
      var data = buf.getChannelData(0);
      for (var i = 0; i < len; i++) { data[i] = (Math.random() * 2 - 1) * (1 - i / len); }
      var src = ctx.createBufferSource(); src.buffer = buf;
      var bp = ctx.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = 2600; bp.Q.value = 1.1;
      var g = ctx.createGain();
      g.gain.setValueAtTime(0.0001, t);
      g.gain.exponentialRampToValueAtTime(0.22, t + 0.004);
      g.gain.exponentialRampToValueAtTime(0.0001, t + 0.05);
      src.connect(bp); bp.connect(g); g.connect(ctx.destination);
      src.start(t); src.stop(t + 0.06);
    } catch (e) {}
  }
  function flipVisible() {
    var p = document.querySelector('.clock-panel[data-panel="flip"]');
    return !!p && !p.hidden && !document.hidden;
  }
  function prefersReduced() {
    return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  }
  function setLayer(el, cls, val) {
    var n = el.querySelector(cls + ' .fl-num');
    if (n) n.textContent = val;
  }

  function setFlip(id, val, first) {
    var el = $(id);
    if (!el || el.dataset.val === val) return false;
    var old = el.dataset.val || '0';
    el.dataset.val = val;
    // 首次静默落位，避免加载时从 0 翻到当前值
    if (first || !el.dataset.init) {
      el.dataset.init = '1';
      setLayer(el, '.fl-top', val);
      setLayer(el, '.fl-bottom', val);
      setLayer(el, '.fl-topflap', val);
      setLayer(el, '.fl-bottomflap', val);
      return false;
    }
    // 两段翻页：上片先翻落（露新上半）、下片再翻入（盖住旧下半）
    setLayer(el, '.fl-top', val);       // 新上半，从上片背后露出
    setLayer(el, '.fl-topflap', old);   // 旧上半，翻走
    setLayer(el, '.fl-bottomflap', val);// 新下半，翻入
    clearTimeout(flipTimers[id]);
    if (prefersReduced()) {
      setLayer(el, '.fl-bottom', val);
      setLayer(el, '.fl-topflap', val);
      return true;
    }
    el.classList.remove('animating');
    void el.offsetWidth;
    el.classList.add('animating');
    flipTimers[id] = setTimeout(function () {
      setLayer(el, '.fl-bottom', val);
      setLayer(el, '.fl-topflap', val);
      el.classList.remove('animating');
    }, 620);
    return true;
  }

  function renderDigital(now) {
    $('dH').textContent = pad(now.getHours());
    $('dM').textContent = pad(now.getMinutes());
    $('dS').textContent = pad(now.getSeconds());
  }

  function renderFlip(now) {
    var changed = false;
    changed = setFlip('fH1', String(Math.floor(now.getHours() / 10))) || changed;
    changed = setFlip('fH2', String(now.getHours() % 10)) || changed;
    changed = setFlip('fM1', String(Math.floor(now.getMinutes() / 10))) || changed;
    changed = setFlip('fM2', String(now.getMinutes() % 10)) || changed;
    changed = setFlip('fS1', String(Math.floor(now.getSeconds() / 10))) || changed;
    changed = setFlip('fS2', String(now.getSeconds() % 10)) || changed;
    if (changed && flipVisible() && !prefersReduced()) playClack();
  }

  function renderZen(now) {
    var h = now.getHours();
    $('zTime').textContent = pad(h) + ':' + pad(now.getMinutes());
    $('zSec').textContent = ':' + pad(now.getSeconds());
    var idx = Math.floor(((h + 1) % 24) / 2);
    $('zShichen').textContent = SHICHEN[idx];
  }

  function renderMeta(now) {
    if (now.getSeconds() === last.s && now.getMinutes() === last.m) return;
    var y = now.getFullYear(), m = now.getMonth() + 1, d = now.getDate();
    $('cDate').textContent = y + '年' + m + '月' + d + '日　' + WEEK[now.getDay()];
    $('cLunar').textContent = lunarText(y, m, d);
  }

  function tick() {
    var now = new Date();
    renderAnalog(now);
    renderDigital(now);
    renderFlip(now);
    renderZen(now);
    renderMeta(now);
    last.s = now.getSeconds();
    last.m = now.getMinutes();
  }

  // ===== 样式切换 =====
  var panels = document.querySelectorAll('.clock-panel');
  var tabs = document.querySelectorAll('.clock-tab');
  function applyStyle(style) {
    panels.forEach(function (p) {
      if (p.dataset.panel === style) { p.hidden = false; p.classList.add('is-active'); }
      else { p.hidden = true; p.classList.remove('is-active'); }
    });
    tabs.forEach(function (t) {
      if (t.dataset.style === style) { t.classList.add('active'); t.setAttribute('aria-selected', 'true'); }
      else { t.classList.remove('active'); t.setAttribute('aria-selected', 'false'); }
    });
    try { localStorage.setItem(STYLE_KEY, style); } catch (e) {}
  }
  tabs.forEach(function (t) {
    t.addEventListener('click', function () { applyStyle(t.dataset.style); });
  });

  // ===== 全屏待机 =====
  var fsBtn = $('fsBtn');
  var standbyExit = $('standbyExit');
  var exitHideTimer = null;
  function isFull() { return !!(document.fullscreenElement || document.webkitFullscreenElement); }
  function doExitFull() {
    if (document.exitFullscreen) document.exitFullscreen();
    else if (document.webkitExitFullscreen) document.webkitExitFullscreen();
  }
  function peekExit() {
    if (!isFull() || !standbyExit) return;
    standbyExit.classList.add('show');
    clearTimeout(exitHideTimer);
    exitHideTimer = setTimeout(function () { standbyExit.classList.remove('show'); }, 5000);
  }
  function hideExit() {
    clearTimeout(exitHideTimer);
    if (standbyExit) standbyExit.classList.remove('show');
  }
  function updateFsUI() {
    var full = isFull();
    document.body.classList.toggle('clock-standby', full);
    if (fsBtn) fsBtn.textContent = full ? '退出待机 (Esc)' : '全屏待机';
    if (full) peekExit();
    else hideExit();
  }
  if (fsBtn) {
    fsBtn.addEventListener('click', function () {
      if (isFull()) {
        doExitFull();
      } else {
        var el = document.documentElement;
        if (el.requestFullscreen) el.requestFullscreen();
        else if (el.webkitRequestFullscreen) el.webkitRequestFullscreen();
      }
    });
  }
  if (standbyExit) standbyExit.addEventListener('click', doExitFull);
  document.addEventListener('mousemove', peekExit);
  document.addEventListener('touchstart', peekExit);
  document.addEventListener('fullscreenchange', updateFsUI);
  document.addEventListener('webkitfullscreenchange', updateFsUI);

  // ===== 生成表盘刻度（60 格，整点加粗） =====
  function buildTicks() {
    var g = $('aTicks');
    if (!g) return;
    var ns = 'http://www.w3.org/2000/svg';
    for (var i = 0; i < 60; i++) {
      var major = (i % 5 === 0);
      var ang = i * 6 * Math.PI / 180;
      var r1 = major ? 150 : 158, r2 = 172;
      var ln = document.createElementNS(ns, 'line');
      ln.setAttribute('class', 'a-tick' + (major ? ' major' : ''));
      ln.setAttribute('x1', (200 + r1 * Math.sin(ang)).toFixed(2));
      ln.setAttribute('y1', (200 - r1 * Math.cos(ang)).toFixed(2));
      ln.setAttribute('x2', (200 + r2 * Math.sin(ang)).toFixed(2));
      ln.setAttribute('y2', (200 - r2 * Math.cos(ang)).toFixed(2));
      g.appendChild(ln);
    }
  }

  // ===== 启动 =====
  buildTicks();
  var saved = null;
  try { saved = localStorage.getItem(STYLE_KEY); } catch (e) {}
  applyStyle(saved && ['analog', 'digital', 'flip', 'zen'].indexOf(saved) >= 0 ? saved : 'analog');
  tick();
  setInterval(tick, 1000);
})();
