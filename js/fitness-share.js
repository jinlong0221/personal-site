/* fitness-share.html 微信轻量分享页：数据 + 星期切换。
   视频只按需加载（preload=none），带 sharecode 参数以便分享链接可访问视频。 */
(function () {
  'use strict';
  var SHARECODE = new URLSearchParams(location.search).get('sharecode') || '';
  function VC(p) { return p + (SHARECODE ? '?sharecode=' + encodeURIComponent(SHARECODE) : ''); }

  var V = {
    squat: {name:"深蹲", v:"video/fitness/01_深蹲.mp4", m:"15 次 × 2 组", t:"屁股往后坐，像坐椅子；膝盖别往里夹"},
    wall: {name:"靠墙俯卧撑", v:"video/fitness/02_靠墙俯卧撑.mp4", m:"12 次 × 2 组", t:"双手扶墙，身体绷直，胸口贴近墙再推回"},
    bridge: {name:"臀桥", v:"video/fitness/03_臀桥.mp4", m:"15 次 × 2 组", t:"躺下屈膝，屁股顶到身体成一条直线"},
    plank: {name:"平板支撑", v:"video/fitness/04_平板支撑.mp4", m:"30 秒 × 2 组", t:"前臂撑地，身体绷直，腰别塌"},
    knees: {name:"高抬腿", v:"video/fitness/05_高抬腿.mp4", m:"30 秒 × 4 组", t:"原地小跑，膝盖尽量抬到腰的高度"},
    jack: {name:"开合步", v:"video/fitness/06_开合步.mp4", m:"30 秒 × 4 组", t:"不跳：脚左右点地，手同时开合"},
    neck: {name:"转脖子", v:"video/fitness/07_转脖子.mp4", m:"左右各 5 圈", t:"肩膀不动，头缓慢绕环，别猛甩"},
    chest: {name:"扩胸", v:"video/fitness/08_扩胸.mp4", m:"15 次", t:"手臂打开向后扩，挺胸，肩胛骨往中间夹"},
    quad: {name:"压大腿前侧", v:"video/fitness/09_压大腿前侧.mp4", m:"每侧 30 秒", t:"单脚站，另一脚往后拉，手抓脚踝贴屁股"},
    calf: {name:"拉小腿", v:"video/fitness/10_拉小腿.mp4", m:"每侧 30 秒", t:"弓步，前腿屈、后腿伸直，后脚跟踩地"},
    toe: {name:"弯腰够脚尖", v:"video/fitness/11_弯腰够脚尖.mp4", m:"30 秒", t:"双腿微屈，慢慢弯腰够脚尖，别猛压"},
    bike: {name:"骑车", v:"video/fitness/12_骑车.mp4", m:"周末 60–90 分钟", t:"匀速骑，能说话不能唱歌；骑完拉拉小腿大腿"}
  };
  var strength = ["squat","wall","bridge","plank","knees","jack"];
  var stretch = ["neck","chest","quad","calf","toe"];
  var days = [
    {d:"周一", s:"上班间隙", when:"上班间隙 25 分钟 + 晚上拉伸 10 分钟", desc:"工作日室内日：力量 + 有氧放上班间隙做，不换衣服；晚上接完娃做拉伸放松。", acts:strength.concat(stretch)},
    {d:"周二", s:"上班间隙", when:"上班间隙 25 分钟 + 晚上拉伸 10 分钟", desc:"同周一节奏。力量四个 + 有氧两个一轮过，晚上拉伸。", acts:strength.concat(stretch)},
    {d:"周三", s:"上班间隙", when:"上班间隙 25 分钟 + 晚上拉伸 10 分钟", desc:"同周一节奏。前两周按这个量，第三周起深蹲加到 20 次、平板加到 40 秒。", acts:strength.concat(stretch)},
    {d:"周四", s:"上班间隙", when:"上班间隙 25 分钟 + 晚上拉伸 10 分钟", desc:"同周一节奏。时间紧就拆成上午 10 分钟力量 + 下午 15 分钟有氧。", acts:strength.concat(stretch)},
    {d:"周五", s:"上班间隙", when:"上班间隙 25 分钟 + 晚上拉伸 10 分钟", desc:"周五接娃较早（17:40 / 20:30），若晚上宽裕可把室内动作挪到傍晚，节奏不变。", acts:strength.concat(stretch)},
    {d:"周六", s:"户外长骑", when:"户外长骑 60–90 分钟", desc:"整块时间给骑车。匀速，能说话不能唱歌。骑完拉小腿和大腿。", acts:["bike","calf","quad"]},
    {d:"周日", s:"轻松骑", when:"轻松骑 40 分钟 + 拉伸", desc:"恢复日：把骑车放慢，当放松；再补一轮拉伸。骑完好好歇。", acts:["bike"].concat(stretch)}
  ];

  function card(k) {
    var a = V[k];
    var videoCell = a.v
      ? '<div class="cell"><div class="lbl">真人示范</div><video src="' + VC(a.v) + '" controls preload="none" playsinline webkit-playsinline x5-playsinline></video></div>'
      : '';
    return '<div class="act"><div class="top"><div class="name">' + a.name + '</div><div class="meta">' + a.m + '</div><div class="tip">' + a.t + '</div></div>' + videoCell + '</div>';
  }

  var tabs = document.getElementById('tabs');
  var daysEl = document.getElementById('days');
  if (!tabs || !daysEl) return;

  var tabsHtml = '', daysHtml = '';
  for (var i = 0; i < days.length; i++) {
    var d = days[i];
    tabsHtml += '<button type="button" class="tab" data-i="' + i + '" aria-selected="false"><div class="d">' + d.d + '</div><div class="s">' + d.s + '</div></button>';
    var cards = '';
    for (var j = 0; j < d.acts.length; j++) cards += card(d.acts[j]);
    daysHtml += '<section class="day" data-i="' + i + '"><div class="dayhead"><h2>' + d.d + '</h2><span class="when">' + d.when + '</span></div><p class="desc">' + d.desc + '</p><div class="grid">' + cards + '</div></section>';
  }
  tabs.innerHTML = tabsHtml;
  daysEl.innerHTML = daysHtml;

  var tabEls = tabs.querySelectorAll('.tab');
  var dayEls = daysEl.querySelectorAll('.day');
  function activate(idx) {
    for (var i = 0; i < tabEls.length; i++) {
      var on = i === idx;
      tabEls[i].classList.toggle('on', on);
      tabEls[i].setAttribute('aria-selected', on ? 'true' : 'false');
      dayEls[i].classList.toggle('on', on);
    }
  }
  for (var k = 0; k < tabEls.length; k++) {
    (function (idx) { tabEls[idx].addEventListener('click', function () { activate(idx); }); })(k);
  }
  var wd = new Date().getDay();
  activate(wd === 0 ? 6 : wd - 1);
})();
