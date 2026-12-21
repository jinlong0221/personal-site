/* 样式切换（纯展示层，操作 CSS 滤镜，不触碰 3D 逻辑）——本站增强 */
(function(){
  'use strict';
  var root=document.documentElement, body=document.body;
  var skins=[
    {id:'gold', name:'经典金', hue:0, bright:1, dot:'linear-gradient(135deg,#ffe9c9,#f0a860)'},
    {id:'ice',  name:'冰蓝',   hue:175, bright:1.15, dot:'linear-gradient(135deg,#bfefff,#4aa8e0)'},
    {id:'rose', name:'绯红',   hue:330, bright:1.1, dot:'linear-gradient(135deg,#ffd0dd,#e05a7a)'},
    {id:'mint', name:'翡翠',   hue:100, bright:1.12, dot:'linear-gradient(135deg,#d6ffd0,#4fc06a)'}
  ];
  var box=document.createElement('div'); box.className='skin';
  var label=document.createElement('div'); label.className='skin-label'; label.textContent='树色'; box.appendChild(label);
  var btns=[];
  skins.forEach(function(s){
    var b=document.createElement('button'); b.type='button'; b.title=s.name; b.setAttribute('aria-label','切换为'+s.name);
    var d=document.createElement('span'); d.className='dot'; d.style.background=s.dot; b.appendChild(d);
    b.addEventListener('click',function(){
      root.style.setProperty('--xm-hue',s.hue+'deg');
      root.style.setProperty('--xm-sat',s.bright);
      btns.forEach(function(x){x.classList.remove('on')}); b.classList.add('on');
      try{ localStorage.setItem('lx_xmas_skin',s.id) }catch(e){}
    });
    box.appendChild(b); btns.push(b);
  });
  body.appendChild(box);
  // 恢复上次选择
  try{
    var last=localStorage.getItem('lx_xmas_skin'), idx=skins.findIndex(function(s){return s.id===last});
    if(idx>0){ btns[idx].click(); }
  }catch(e){}
  btns[0].classList.add('on');

  // 顶部导航自动隐藏：静置 2.6s 后淡出，鼠标移到屏幕顶部唤醒
  var t;
  function wake(){ body.classList.remove('xmas-idle'); clearTimeout(t); t=setTimeout(function(){ body.classList.add('xmas-idle') },2600); }
  document.addEventListener('mousemove',function(e){ if(e.clientY<80) wake(); });
  document.addEventListener('keydown',wake);
  wake();

  // 微信/车机等环境提示
  if(/MicroMessenger/i.test(navigator.userAgent)){
    window.addEventListener('DOMContentLoaded',function(){
      var el=document.getElementById('hint');
      if(el) el.textContent='微信内可能无法开摄像头 · 点右上角「…」用浏览器打开体验完整手势';
    });
  }
})();
