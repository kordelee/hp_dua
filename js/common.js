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

// 스크롤 시 천천히 떠오르기 (v5.8: 섹션의 라벨·제목·글·카드에 자동으로 붙이고, 같은 줄은 조금씩 늦게)
const ANIM=document.documentElement.classList.contains('anim');
if(ANIM){const SEL='.label,h2,.h2,.lead,.svc,.acc,.st,.fig,.pd,.v,.sd,.case-mini,.svc-jump,.faq > *,form,aside,.c-side,.vm,.brand-mark,.big,.sub,.m-chero .hero-in > *';
  const first=document.querySelector('main > section');
  const picked=[...document.querySelectorAll('main '+SEL.split(',').join(',main '))].filter(el=>!(first&&first.classList.contains('hero-bg')&&first.contains(el)));
  const set=new Set(picked);
  picked.forEach(el=>{let p=el.parentElement,inside=false;while(p&&p!==document.body){if(set.has(p)||p.classList.contains('rv')){inside=true;break}p=p.parentElement}
    if(!inside)el.classList.add('rv')});
  const groups=new Map();document.querySelectorAll('main .rv').forEach(el=>{const k=el.parentElement;groups.set(k,(groups.get(k)||0)+1);const i=groups.get(k)-1;if(i)el.style.transitionDelay=Math.min(i,5)*.09+'s'})}
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){const el=e.target;el.classList.add('in');io.unobserve(el);
  setTimeout(()=>{el.classList.remove('rv','in');el.style.transitionDelay=''},1700)}}),{threshold:.12,rootMargin:'0px 0px -6% 0px'});
document.querySelectorAll('.rv').forEach(el=>{if(ANIM)io.observe(el);else el.classList.remove('rv')});

// 사진 배경이 스크롤보다 조금 느리게 움직임 (첫 화면·Contact 사진)
if(ANIM){const pics=[...document.querySelectorAll('.hero-bg .bgpic img')];let tick=false;
  const par=()=>{tick=false;const vh=innerHeight;pics.forEach(img=>{const r=img.closest('.hero-bg').getBoundingClientRect();
    if(r.bottom<0||r.top>vh)return;const p=Math.max(-1,Math.min(1,(r.top+r.height/2-vh/2)/vh));img.style.transform='translate3d(0,'+(p*36).toFixed(1)+'px,0) scale(1.1)'})};
  addEventListener('scroll',()=>{if(!tick){tick=true;requestAnimationFrame(par)}},{passive:true});addEventListener('resize',par);par()}
// 실적 숫자: 화면에 보이면 0부터 목표 숫자까지 올라감 (움직임 줄이기 설정이면 바로 최종값)
(()=>{const els=document.querySelectorAll('.cnt');if(!els.length)return;
const still=matchMedia('(prefers-reduced-motion: reduce)').matches;
const run=el=>{const to=+el.dataset.to,dur=Math.min(2200,900+to*12),t0=performance.now();
  const step=t=>{const k=Math.min(1,(t-t0)/dur),e=1-Math.pow(1-k,3);el.textContent=Math.round(to*e).toLocaleString('ko-KR');if(k<1)requestAnimationFrame(step)};
  requestAnimationFrame(step)};
const co=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){co.unobserve(e.target);if(!still)run(e.target)}}),{threshold:.5});
els.forEach(el=>{if(!still)el.textContent='0';co.observe(el)})})();
