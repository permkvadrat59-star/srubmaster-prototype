(function(){
var $=function(s,r){return (r||document).querySelector(s)}, $$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
var RM=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
var SM=window.SM||{}, HOME=SM.page==='home';
var yr=$('#year');if(yr)yr.textContent=new Date().getFullYear();

/* цели Метрики. Номер счетчика задается в SM.ym, пока 0 цели копятся в SM.goals */
SM.goals=[];
function goal(name,params){SM.goals.push(name);if(SM.ym&&typeof window.ym==='function')window.ym(SM.ym,'reachGoal',name,params)}
document.addEventListener('click',function(e){
  var a=e.target.closest&&e.target.closest('a,button');if(!a)return;
  var h=a.getAttribute('href')||'';
  if(a.dataset.goal)goal(a.dataset.goal);
  else if(h.indexOf('tel:')===0)goal('phone_click');
  else if(h.indexOf('mailto:')===0)goal('mail_click');
  else if(/vk\.(ru|com)\/srubmaste/.test(h))goal('vk_click');
});

/* источник визита. Последний непрямой заход хранится 90 дней и уходит в заявку */
var SRC_KEY='sm_src';
function readSrc(){try{var o=JSON.parse(localStorage.getItem(SRC_KEY)||'null');return o&&Date.now()-o.t<7776e6?o:null}catch(x){return null}}
(function(){
  var q=new URLSearchParams(location.search), o={t:Date.now(),land:''}, any=false;
  ['utm_source','utm_medium','utm_campaign','utm_content','utm_term','yclid','gclid'].forEach(function(k){var v=q.get(k);if(v){o[k]=v.slice(0,120);any=true}});
  try{o.land=HOME?'главная':decodeURIComponent(location.pathname).split('/').slice(-2).join('/').replace(/^\//,'')}catch(x){}
  var ref='';try{ref=document.referrer?new URL(document.referrer).hostname:''}catch(x){}
  if(ref&&ref!==location.hostname){o.ref=ref;any=true}
  if(any||!readSrc()){try{localStorage.setItem(SRC_KEY,JSON.stringify(o))}catch(x){}}
})();
function srcFields(){
  var o=readSrc()||{}, f={};
  ['utm_source','utm_medium','utm_campaign','utm_content','utm_term'].forEach(function(k){if(o[k])f[k.toUpperCase()]=o[k]});
  var d=['Страница входа '+(o.land||'главная'),o.ref?'Переход с '+o.ref:(o.utm_source?'':'Прямой заход'),o.yclid?'yclid '+o.yclid:'',o.gclid?'gclid '+o.gclid:''].filter(Boolean);
  f.SOURCE_DESCRIPTION=d.join('. ');
  return f;
}
function withSrc(L){var f=srcFields();for(var k in f)L[k]=f[k];return L}
SM.srcFields=srcFields;

/* шапка и меню */
var hdr=$('#hdr');
function onScroll(){hdr.classList.toggle('is-scrolled',window.scrollY>8)}
window.addEventListener('scroll',onScroll,{passive:true});onScroll();
var burger=$('.burger');
function menu(open){burger.setAttribute('aria-expanded',String(open));document.body.classList.toggle('menu-open',open)}
burger.addEventListener('click',function(){menu(burger.getAttribute('aria-expanded')!=='true')});
$$('#nav a').forEach(function(a){a.addEventListener('click',function(){menu(false)})});
var jn=$('#nav [data-nav="journal"]');
if(jn&&(SM.page==='journal'||SM.page==='post')){jn.classList.add('is-on');jn.setAttribute('aria-current',SM.page==='journal'?'page':'true')}
document.addEventListener('keydown',function(e){if(e.key==='Escape'){menu(false);if(document.body.classList.contains('notes'))setNotes(false)}});

/* появление плиток */
if('IntersectionObserver' in window && !RM){
  document.documentElement.classList.add('js-rv');
  var io=new IntersectionObserver(function(es){es.forEach(function(e){
    if(!e.isIntersecting)return;var el=e.target;el.classList.add('in');io.unobserve(el);
    setTimeout(function(){el.removeAttribute('data-reveal');el.style.removeProperty('--d')},1300);
  })},{threshold:.12,rootMargin:'0px 0px -40px 0px'});
  $$('[data-reveal]').forEach(function(el){
    var sib=Array.prototype.filter.call(el.parentElement.children,function(c){return c.hasAttribute('data-reveal')});
    el.style.setProperty('--d',(sib.indexOf(el)%4)*70+'ms');io.observe(el);
  });
}

/* активный пункт меню */
var links=$$('#nav a'), byId={};
links.forEach(function(a){var h=a.getAttribute('href');if(h.charAt(0)==='#')byId[h.slice(1)]=a});
if(HOME&&'IntersectionObserver' in window){
  var spy=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){links.forEach(function(l){l.classList.remove('is-on')});byId[e.target.id]&&byId[e.target.id].classList.add('is-on')}})},{rootMargin:'-45% 0px -50% 0px'});
  Object.keys(byId).forEach(function(id){var s=document.getElementById(id);s&&spy.observe(s)});
}

/* телефон */
function digits(v){return String(v||'').replace(/\D/g,'')}
function fmtPhone(v){var d=digits(v);if(!d)return '';if(d[0]==='8')d='7'+d.slice(1);if(d[0]!=='7')d='7'+d;d=d.slice(0,11);
  var s='+7';if(d.length>1)s+=' ('+d.slice(1,4);if(d.length>=4)s+=')';if(d.length>4)s+=' '+d.slice(4,7);if(d.length>7)s+='-'+d.slice(7,9);if(d.length>9)s+='-'+d.slice(9,11);return s}
$$('input[type=tel]').forEach(function(i){
  i.addEventListener('input',function(){var p=i.selectionStart===i.value.length;i.value=fmtPhone(i.value);if(p)i.setSelectionRange(i.value.length,i.value.length)});
  i.addEventListener('focus',function(){if(!i.value)i.value='+7 '});
  i.addEventListener('blur',function(){if(digits(i.value).length<=1)i.value=''});
});

/* расчет */
var Q=$('#quiz'), form=$('#qform');
if(Q&&form){
var FLOW={house:['what','size','kit','where','contact'],banya:['what','size','kit','where','contact'],brus:['what','volume','kit','where','contact'],wood:['what','wood','pickup','where','contact']};
var T={what:{house:'Дом из сруба',banya:'Баня',brus:'Профилированный брус',wood:'Пиломатериал'},
  kit:{build:'С доставкой и сборкой',turnkey:'Под ключ'},pickup:{self:'Самовывоз со склада',deliv:'Доставка на участок'},
  when:{soon:'В ближайшие 3 месяца',year:'В течение года',look:'Пока присматриваюсь'},ch:{call:'Звонок',max:'MAX',vk:'ВКонтакте'},
  vol:{project:'Посчитать по проекту',unknown:'Пока не знаю'}};
var flow=FLOW.house, idx=0, steps={};
$$('.q-step',Q).forEach(function(f){steps[f.dataset.step]=f});
function val(n){var e=form.querySelector('[name="'+n+'"]:checked');return e?e.value:''}
function vals(n){return $$('[name="'+n+'"]:checked',form).map(function(e){return e.value})}
function txt(n){var e=form.elements[n];return e?String(e.value).trim():''}
function check(n,v){var e=form.querySelector('[name="'+n+'"][value="'+v+'"]');if(e)e.checked=true;return e}
function summary(){
  var w=val('what'), r={what:T.what[w]||'',size:'',kit:'',where:txt('where'),when:T.when[val('when')]||''};
  if(w==='house'||w==='banya'){var s=val('size');r.size=s==='custom'?txt('sizeCustom'):s==='unknown'?'Пока не знаю':s}
  if(w==='brus'){var v=val('vol');r.size=v==='known'?(txt('volVal')?txt('volVal')+' м³':''):(T.vol[v]||'')}
  if(w==='wood'){var k=vals('wkind').join(', '),g=val('wgrade'),wv=txt('wVal');r.size=[k,g,wv?wv+' м³':''].filter(Boolean).join(', ')}
  if(w==='wood')r.kit=T.pickup[val('pickup')]||'';
  else{var kt=val('kit');r.kit=kt==='only'?(w==='brus'?'Только брус':'Только сруб'):(T.kit[kt]||'')}
  return r;
}
function renderSum(){
  var r=summary(), w=val('what');
  $('#s-size-l').textContent=w==='brus'?'Объем':w==='wood'?'Что и сколько':'Размер';
  $('#s-kit-l').textContent=w==='wood'?'Получение':'Комплектация';
  ['what','size','kit','where','when'].forEach(function(k){var dd=$('#s-'+k);dd.textContent=r[k]||(k==='where'||k==='when'?'не указано':'не выбрано');dd.classList.toggle('empty',!r[k])});
}
function err(k,m){var e=$('.q-err',steps[k]);if(e)e.textContent=m||''}
function ok(k){
  var m='';
  if(k==='what'&&!val('what'))m='Выберите, что вам нужно';
  if(k==='size'){var s=val('size');if(!s)m='Выберите размер или отметьте, что пока не знаете';else if(s==='custom'&&!txt('sizeCustom'))m='Впишите свой размер'}
  if(k==='volume'){var v=val('vol');if(!v)m='Выберите вариант или впишите объем';else if(v==='known'&&!txt('volVal'))m='Впишите объем в кубометрах'}
  if(k==='wood'&&!vals('wkind').length&&!txt('wVal'))m='Отметьте материал или впишите объем';
  if(k==='kit'&&!val('kit'))m='Выберите комплектацию';
  if(k==='pickup'&&!val('pickup'))m='Выберите способ получения';
  if(k==='contact'){if(digits(txt('phone')).length!==11)m='Проверьте номер телефона';else if(!form.elements.agree.checked)m='Отметьте согласие на обработку данных'}
  err(k,m);return !m;
}
function go(n,focus){
  idx=Math.max(0,Math.min(n,flow.length-1));
  $$('.q-step',Q).forEach(function(f){f.classList.remove('is-on')});
  var key=flow[idx], f=steps[key];f.classList.add('is-on');
  $('.q-prog i',Q).style.width=((idx+1)/flow.length*100)+'%';
  $('#q-n').textContent=idx+1;
  $('.q-back',Q).hidden=idx===0;
  $('.q-next',Q).hidden=key==='contact';
  if(key==='kit'){var b=val('what')==='brus';$('#kit-only').textContent=b?'Только брус':'Только сруб';$('#kit-only-s').textContent=b?'Заберете со склада или привезем':'Собираете своими силами'}
  if(focus!==false){var h=$('.q-h',f);h&&h.focus({preventScroll:true})}
  renderSum();
}
$('.q-next',Q).addEventListener('click',function(){if(ok(flow[idx]))go(idx+1)});
$('.q-back',Q).addEventListener('click',function(){go(idx-1)});
var AUTO={what:1,kit:1,pickup:1};
var started=false;
form.addEventListener('change',function(e){
  var n=e.target.name, v=e.target.value;
  if(!started){started=true;goal('quiz_start')}
  if(n==='what'){flow=FLOW[v]}
  renderSum();err(flow[idx],'');
  if(AUTO[n]||(n==='size'&&v!=='custom')||(n==='vol'&&v!=='known')){
    if(n==='size')form.elements.sizeCustom.value='';
    if(n==='vol')form.elements.volVal.value='';
    setTimeout(function(){go(idx+1)},RM?0:240);
  }
});
form.addEventListener('input',function(e){
  if(e.target.name==='sizeCustom'&&e.target.value.trim())check('size','custom');
  if(e.target.name==='volVal'&&e.target.value.trim())check('vol','known');
  renderSum();
});
form.addEventListener('keydown',function(e){if(e.key==='Enter'&&e.target.tagName==='INPUT'&&flow[idx]!=='contact'){e.preventDefault();if(ok(flow[idx]))go(idx+1)}});
function lead(){
  var w=val('what'), r=summary(), kt=val('kit');
  return {TITLE:'Сайт, '+r.what+(r.size?', '+r.size:''),SOURCE_ID:'WEB',NAME:txt('name'),
    PHONE:[{VALUE:'+'+digits(txt('phone')),VALUE_TYPE:'MOBILE'}],
    UF_CRM_SM_DIR:w==='wood'?'Пиломатериал':(kt==='turnkey'?'Стройка':'Срубы и брус'),
    UF_CRM_SM_OBJ:w==='house'?'Дом':w==='banya'?'Баня':r.what,UF_CRM_SM_SIZE:r.size,UF_CRM_SM_ADDR:r.where,
    COMMENTS:[r.kit,r.when,'Связь '+(T.ch[val('ch')]||'Звонок')].filter(Boolean).join('. ')};
}
form.addEventListener('submit',function(e){
  e.preventDefault();if(!ok('contact'))return;
  var L=withSrc(lead());if(window.console)console.info('Лид для Битрикс24',L);
  goal('quiz_submit',{what:val('what')});SM.lastLead=L;
  $('#q-done-name').textContent=txt('name')?', '+txt('name'):'';
  $('#q-json').textContent=JSON.stringify(L,null,2);
  Q.classList.add('is-done');
});
$('#q-again').addEventListener('click',function(){form.reset();$('#q-json').textContent='';Q.classList.remove('is-done');flow=FLOW.house;$$('.fp').forEach(function(x){x.classList.remove('is-on')});go(0)});
function preset(w,kit){
  if(w==='turnkey'){w='house';kit='turnkey'}
  if(w&&!FLOW[w])w='';
  if(w&&check('what',w))flow=FLOW[w];
  if(kit)check('kit',kit);
  Q.classList.remove('is-done');
  go(w?1:0,false);
}
$$('[data-preset]').forEach(function(a){a.addEventListener('click',function(){preset(a.dataset.preset,a.dataset.kit)})});
$$('.fp').forEach(function(b){b.addEventListener('click',function(){
  var w=val('what');$$('.fp').forEach(function(x){x.classList.toggle('is-on',x===b)});
  check('size',b.dataset.size);form.elements.sizeCustom.value='';Q.classList.remove('is-done');
  if(w==='house'||w==='banya'){flow=FLOW[w];go(2,false)}else{go(0,false)}
  document.getElementById('calc').scrollIntoView({behavior:RM?'auto':'smooth'});
})});
go(0,false);
/* расчет по ссылке со статьи, например index.html?calc=banya#calc */
(function(){
  var q=new URLSearchParams(location.search), c=q.get('calc');
  if(!c)return;preset(c,q.get('kit'));goal('quiz_from_link',{calc:c});
  q.delete('calc');q.delete('kit');
  try{history.replaceState(null,'',location.pathname+(q.toString()?'?'+q:'')+'#calc')}catch(x){}
  var el=document.getElementById('calc');if(el)setTimeout(function(){el.scrollIntoView({behavior:'auto'})},60);
})();
}

/* короткая форма */
var mini=$('#mini');
if(mini)mini.addEventListener('submit',function(e){
  e.preventDefault();var m='';
  if(digits(mini.elements.phone.value).length!==11)m='Проверьте номер телефона';else if(!mini.elements.agree.checked)m='Отметьте согласие на обработку данных';
  $('.q-err',mini).textContent=m;if(m)return;
  var L=withSrc({TITLE:'Сайт, обратный звонок',SOURCE_ID:'CALLBACK',NAME:mini.elements.name.value.trim(),PHONE:[{VALUE:'+'+digits(mini.elements.phone.value),VALUE_TYPE:'MOBILE'}]});
  if(window.console)console.info('Лид для Битрикс24',L);SM.lastLead=L;goal('callback_submit');
  $('#callback').classList.add('is-sent');
});

/* ссылка на политику в прототипе */
$$('[data-policy]').forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();setNotes(true)})});

/* нижняя панель на телефоне */
var mbar=$('#mbar'), vis={top:true,calc:false,contact:false};
if(!HOME){var ms=function(){mbar.classList.toggle('show',window.scrollY>360)};window.addEventListener('scroll',ms,{passive:true});ms()}
else if('IntersectionObserver' in window){
  var mo=new IntersectionObserver(function(es){es.forEach(function(e){vis[e.target.id]=e.isIntersecting});mbar.classList.toggle('show',!vis.top&&!vis.calc&&!vis.contact)},{threshold:0});
  ['top','calc','contact'].forEach(function(id){mo.observe(document.getElementById(id))});
}

/* фильтр журнала */
var jf=$('.jf');
if(jf){
  var cards=$$('.g-jl .jc'), empty=$('.jl-empty');
  var setF=function(f){
    $$('button',jf).forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.f===f))});
    var n=0;cards.forEach(function(c){var on=f==='all'||c.dataset.type===f;c.hidden=!on;if(on){n++;c.classList.add('in')}});
    if(empty)empty.hidden=n>0;
    try{history.replaceState(null,'',f==='all'?location.pathname:location.pathname+'#'+f)}catch(x){}
  };
  $$('button',jf).forEach(function(b){b.addEventListener('click',function(){setF(b.dataset.f)})});
  var fromHash=function(){var fh=location.hash.slice(1)||'all';if($('[data-f="'+fh+'"]',jf))setF(fh)};
  if(location.hash)fromHash();
  window.addEventListener('hashchange',fromHash);
}

/* оглавление статьи */
var toc=$$('.toc a');
if(toc.length&&'IntersectionObserver' in window){
  var tmap={};toc.forEach(function(a){tmap[a.getAttribute('href').slice(1)]=a});
  var tio=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){toc.forEach(function(a){a.classList.remove('is-on')});tmap[e.target.id]&&tmap[e.target.id].classList.add('is-on')}})},{rootMargin:'-20% 0px -70% 0px'});
  Object.keys(tmap).forEach(function(id){var el=document.getElementById(id);el&&tio.observe(el)});
}

/* поделиться */
$$('[data-copy]').forEach(function(b){b.addEventListener('click',function(){
  var u=b.dataset.copy||location.href, t=b.textContent;
  var done=function(){b.textContent='Ссылка скопирована';setTimeout(function(){b.textContent=t},1800)};
  if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(u).then(done,done);else done();
  goal('share_copy');
})});

/* заметки к прототипу */
var built=false;
/* карта в контактах. Библиотека грузится, когда блок подходит к экрану, до этого стоит кнопка на Яндекс Карты */
var mbox=$('#map-box');
/* с диска (file:) сервер карт плитки не отдает, там остается кнопка на Яндекс Карты */
if(mbox&&location.protocol!=='file:'){
  var mtile=mbox.parentNode, mstarted=false;
  var mload=function(){
    if(mstarted)return;mstarted=true;
    var l=document.createElement('link');l.rel='stylesheet';l.href=SM.root+'vendor/leaflet.css';document.head.appendChild(l);
    var s=document.createElement('script');s.src=SM.root+'vendor/leaflet.js';s.onload=minit;document.head.appendChild(s);
  };
  var minit=function(){
    var L=window.L;if(!L)return;
    var lat=+mbox.dataset.lat, lon=+mbox.dataset.lon, z=+mbox.dataset.z||14, logo=$('.hdr .brand svg');
    var map=L.map(mbox,{scrollWheelZoom:false,dragging:!L.Browser.mobile,keyboard:true}).setView([lat,lon],z);
    map.attributionControl.setPrefix('<a href="https://leafletjs.com" target="_blank" rel="noopener">Leaflet</a>');
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:18,attribution:'&copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">участники OpenStreetMap</a>'}).addTo(map);
    L.marker([lat,lon],{interactive:false,keyboard:false,icon:L.divIcon({className:'mk',iconSize:[48,48],iconAnchor:[24,58],
      html:'<span class="mk-pin">'+(logo?logo.outerHTML:'')+'</span><span class="mk-l">СрубМастер<small>производство</small></span>'})}).addTo(map);
    map.panBy([Math.round(Math.min(90,mbox.clientWidth*.14)),0],{animate:false});
    map.once('zoomstart dragstart',function(){goal('map_use')});
    mtile.classList.add('is-map');SM.map=map;
  };
  if('IntersectionObserver' in window){var mio=new IntersectionObserver(function(es){if(es[0].isIntersecting){mio.disconnect();mload()}},{rootMargin:'600px 0px'});mio.observe(mbox)}
  else mload();
}

function buildNotes(){
  if(built)return;built=true;var n=0, list=$('#nt-list');
  $$('[data-note]').forEach(function(el){
    var box=document.createElement('span');box.className='nt-badges';
    el.getAttribute('data-note').split('|').forEach(function(t){
      n++;var b=document.createElement('span');b.className='nt-b';b.textContent=n;box.appendChild(b);
      var li=document.createElement('li'), num=document.createElement('span'), tx=document.createElement('span');
      num.className='nt-n';num.textContent=n;tx.textContent=t.trim();li.appendChild(num);li.appendChild(tx);
      li.addEventListener('click',function(){el.scrollIntoView({behavior:RM?'auto':'smooth',block:'center'});el.classList.remove('nt-flash');void el.offsetWidth;el.classList.add('nt-flash')});
      list.appendChild(li);
    });
    (el.tagName==='DETAILS'?el.querySelector('summary'):el).appendChild(box);
  });
  $('#nt-count').textContent=n;
}
function setNotes(on){document.body.classList.toggle('notes',on);if(on)buildNotes();try{history.replaceState(null,'',on?'#notes':location.pathname+location.search)}catch(x){}}
$$('[data-notes]').forEach(function(b){b.addEventListener('click',function(){setNotes(!document.body.classList.contains('notes'))})});
$('#nt-close').addEventListener('click',function(){setNotes(false)});
if(location.hash==='#notes')setNotes(true);
})();
