// 헤더: 배경 영역을 지나면 아이보리 배경으로
const hd=document.querySelector('header');
const hero=document.querySelector('.hero-bg');
const solidAt=(!hero||hero.classList.contains('solid'))?-1:hero.offsetHeight-90;
function onScroll(){hd.classList.toggle('solid',scrollY>solidAt)}
addEventListener('scroll',onScroll,{passive:true});onScroll();

// 전체 메뉴 (모바일·태블릿)
const ov=document.getElementById('overlay');
document.querySelectorAll('[data-menu]').forEach(b=>b.addEventListener('click',()=>{ov.classList.toggle('open');document.body.style.overflow=ov.classList.contains('open')?'hidden':''}));
ov.querySelectorAll('a').forEach(a=>a.addEventListener('click',()=>{ov.classList.remove('open');document.body.style.overflow=''}));

// Main 시즌 배경: 날짜에 따라 파일 이름 앞부분을 바꾼다 (PRD 4.5)
const SEASONS=[
  {key:'christmas',from:[11,1],to:[12,25],greeting:'한 해 동안 애쓰신 대표님께, 따뜻한 크리스마스를 전합니다.'},
  {key:'newyear',from:[12,26],to:[2,29],greeting:'하얀 첫걸음처럼, 새로운 한 해를 함께 설계합니다.'},
  {key:'spring',from:[3,1],to:[5,31],greeting:'새로 피어나는 계획, CLSide가 곁에서 돕겠습니다.'}
];
function seasonOf(d){const m=d.getMonth()+1,day=d.getDate(),v=m*100+day;
  for(const s of SEASONS){const a=s.from[0]*100+s.from[1],b=s.to[0]*100+s.to[1];
    if(a<=b?(v>=a&&v<=b):(v>=a||v<=b))return s}
  return {key:'default',greeting:'혼자 고민하지 마세요. 결정의 순간, 곁에 있겠습니다.'}}
function setPrefix(pic,prefix){pic.dataset.prefix=prefix;
  const [m,t]=pic.querySelectorAll('source'),img=pic.querySelector('img'),f='assets/images/'+prefix;
  m.srcset=f+'750_1334.webp';t.srcset=f+'1536_2048.webp';
  img.srcset=f+'1920_1080.webp 1920w, '+f+'2560_1440.webp 2560w';img.src=f+'1920_1080.webp'}
const seasonPic=document.querySelector('.bgpic[data-season]');
if(seasonPic){const s=seasonOf(new Date());setPrefix(seasonPic,'main_'+s.key+'_');
  const g=document.getElementById('seasonGreeting');
  if(g){g.innerHTML=s.greeting||'<span class="empty">'+({christmas:'크리스마스',newyear:'새해',spring:'봄',default:'기본'})[s.key]+' 인사 문구</span>'}
  const hint=seasonPic.parentElement.querySelector('.bg-hint');if(hint)hint.textContent='배경 이미지 자리 · assets/images/main_'+s.key+'_가로_세로.webp · 오늘 날짜 기준 시즌: '+s.key}

// 배경 이미지 파일이 없으면 자리표시로
document.querySelectorAll('.bgpic img').forEach(img=>{
  const sec=img.closest('.hero-bg');
  const fail=()=>{const pic=img.closest('.bgpic');
    if(pic.dataset.season!==undefined&&!/default_$/.test(pic.dataset.prefix)){setPrefix(pic,'main_default_');return}
    sec.classList.add('noimg')};
  img.addEventListener('error',fail);
  if(img.complete&&img.naturalWidth===0&&img.getAttribute('src'))fail();
});

// AX 아코디언: PC·태블릿은 마우스를 올리거나 누르면, 모바일은 누르면 그 칸만 펼침
document.querySelectorAll('.acc').forEach(acc=>{const ps=[...acc.querySelectorAll('.acc-p')];
  const open=p=>ps.forEach(x=>{const on=x===p;x.classList.toggle('open',on);x.setAttribute('aria-expanded',on)});
  ps.forEach(p=>{p.addEventListener('click',()=>open(p));p.addEventListener('mouseenter',()=>{if(matchMedia('(min-width:768px)').matches)open(p)})})});

// v6.0 움직임 (2026-12-22): 줄 단위 제목, 라벨 선, 사진 걷힘, 헤더 숨김, 진행 막대, 페이지 전환
const ROOT=document.documentElement,ANIM=ROOT.classList.contains('anim'),MOTION=ANIM&&!ROOT.classList.contains('rm');
const heroFirst=(()=>{const f=document.querySelector('main > section');return f&&f.classList.contains('hero-bg')?f:null})();
if(ANIM){
  // 큰 제목을 줄마다 나눔
  document.querySelectorAll('.hero-bg h1, main h2.h2').forEach(h=>{
    h.innerHTML=h.innerHTML.split(/<br\s*\/?>/i).map(x=>'<span class="ln"><span class="lni">'+x.trim()+'</span></span>').join('');h.classList.add('lm')});
  // 첫 화면 제목·라벨은 바로 시작
  if(heroFirst)requestAnimationFrame(()=>requestAnimationFrame(()=>heroFirst.querySelectorAll('.lm').forEach(h=>h.classList.add('in'))));
  document.querySelectorAll('main .label').forEach(l=>{l.classList.add('lbl');if(heroFirst&&heroFirst.contains(l))setTimeout(()=>l.classList.add('in'),ROOT.classList.contains('enter')?1000:150)});
  const SEL='.lead,.svc,.acc,.st,.fig,.pd,.v,.sd,.case-mini,.svc-jump,.faq > *,form,aside,.c-side,.vm,.brand-mark,.big,.sub,.m-chero .hero-in > *:not(h1):not(.label),.c-mail,.c-co';
  const picked=[...document.querySelectorAll(SEL.split(',').map(x=>'main '+x).join(','))].filter(el=>!(heroFirst&&heroFirst.contains(el))&&!el.classList.contains('lm')&&!el.classList.contains('label'));
  const set=new Set(picked);
  picked.forEach(el=>{let p=el.parentElement,inside=false;while(p&&p!==document.body){if(set.has(p)||p.classList.contains('rv')){inside=true;break}p=p.parentElement}
    if(!inside)el.classList.add('rv')});
  const groups=new Map();document.querySelectorAll('main .rv').forEach(el=>{const k=el.parentElement;groups.set(k,(groups.get(k)||0)+1);const i=groups.get(k)-1;if(i)el.style.transitionDelay=Math.min(i,5)*.11+'s'});
  // 메인 첫 화면 스크롤 안내
  if(heroFirst&&document.querySelector('.bgpic[data-season]')){const a=document.createElement('a');a.className='scroll-cue';a.href='#'+((heroFirst.nextElementSibling||{}).id||'');a.setAttribute('aria-label','아래로');a.innerHTML='<span>SCROLL</span><i></i>';
    a.addEventListener('click',e=>{e.preventDefault();const n=heroFirst.nextElementSibling;if(n)scrollTo({top:n.offsetTop-60,behavior:MOTION?'smooth':'auto'})});heroFirst.appendChild(a)}
}
// 사진이 걷히는 칸은 자기 자신이 잘려 있어 감지가 안 되므로 부모를 지켜본다
const watch=new Map();
const io=new IntersectionObserver(es=>es.forEach(e=>{if(!e.isIntersecting)return;io.unobserve(e.target);(watch.get(e.target)||[]).forEach(el=>{el.classList.add('in');
  if(el.classList.contains('rv'))setTimeout(()=>{el.classList.remove('rv','in');el.style.transitionDelay=''},2400)})}),{threshold:.12,rootMargin:'0px 0px -8% 0px'});
document.querySelectorAll('.rv, main .lm, main .label.lbl').forEach(el=>{if(heroFirst&&heroFirst.contains(el))return;if(!ANIM){el.classList.remove('rv');return}
  const t=el.matches('.acc,.brand-mark')?el.parentElement:el;if(!watch.has(t)){watch.set(t,[]);io.observe(t)}watch.get(t).push(el)});

if(MOTION){
  // 사진 배경이 스크롤보다 조금 느리게 (첫 화면·Contact 사진)
  const pics=[...document.querySelectorAll('.hero-bg .bgpic img')];
  const prog=document.createElement('div');prog.className='prog';document.body.appendChild(prog);
  let tick=false,lastY=scrollY;
  const frame=()=>{tick=false;const vh=innerHeight,y=scrollY;
    pics.forEach(img=>{const r=img.closest('.hero-bg').getBoundingClientRect();
      if(r.bottom<0||r.top>vh)return;const p=Math.max(-1,Math.min(1,(r.top+r.height/2-vh/2)/vh));img.style.transform='translate3d(0,'+(p*60).toFixed(1)+'px,0) scale(1.14)'});
    const max=document.documentElement.scrollHeight-vh;prog.style.transform='scaleX('+(max>0?y/max:0).toFixed(4)+')';
    if(!document.getElementById('overlay').classList.contains('open')){if(y>lastY+4&&y>(solidAt>0?solidAt:200))hd.classList.add('hide');else if(y<lastY-4||y<120)hd.classList.remove('hide')}
    lastY=y};
  addEventListener('scroll',()=>{if(!tick){tick=true;requestAnimationFrame(frame)}},{passive:true});addEventListener('resize',frame);frame();
}
if(ANIM){
  // 다른 페이지로 갈 때 살짝 흐려지며 넘어감
  document.addEventListener('click',e=>{const a=e.target.closest('a[href]');if(!a||e.defaultPrevented||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey||a.target==='_blank')return;
    const h=a.getAttribute('href');if(!h||h[0]==='#'||/^(mailto|tel|javascript):/i.test(h))return;
    const u=new URL(a.href,location.href);if(u.origin!==location.origin||(u.pathname===location.pathname&&u.hash))return;
    e.preventDefault();ROOT.classList.add('leaving');setTimeout(()=>{location.href=a.href},320)});
  addEventListener('pageshow',e=>{if(e.persisted)ROOT.classList.remove('leaving')});
}
// 실적 숫자: 화면에 보이면 0부터 목표 숫자까지 올라감 (움직임 줄이기 설정이면 바로 최종값)
(()=>{const els=document.querySelectorAll('.cnt');if(!els.length)return;
const still=matchMedia('(prefers-reduced-motion: reduce)').matches;
const run=el=>{const to=+el.dataset.to,dur=Math.min(2200,900+to*12),t0=performance.now();
  const step=t=>{const k=Math.min(1,(t-t0)/dur),e=1-Math.pow(1-k,3);el.textContent=Math.round(to*e).toLocaleString('ko-KR');if(k<1)requestAnimationFrame(step)};
  requestAnimationFrame(step)};
const co=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){co.unobserve(e.target);if(!still)run(e.target)}}),{threshold:.5});
els.forEach(el=>{if(!still)el.textContent='0';co.observe(el)})})();
