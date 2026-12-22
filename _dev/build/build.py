import re, pathlib
# Windows에서도 한글이 깨지지 않게 파일은 항상 UTF-8로 읽고 쓴다
_rt, _wt = pathlib.Path.read_text, pathlib.Path.write_text
pathlib.Path.read_text = lambda self, encoding='utf-8', **k: _rt(self, encoding=encoding, **k)
pathlib.Path.write_text = lambda self, data, encoding='utf-8', **k: _wt(self, data, encoding=encoding, **k)
# v5.7 (2026-12-21 Tony) 저장소를 실제 사이트 구조로: 루트에 페이지, css/, js/, assets/. 이 스크립트는 _dev/build/ 에 있다.
B = pathlib.Path(__file__).resolve().parent
OUT = B.parent.parent  # 저장소 루트
old_index = (B/'old_index.html').read_text()
old_consult = (B/'old_consult.html').read_text()
old_about = (B/'old_about.html').read_text()

VER = 'v6.0'
SITE_URL = 'https://kordelee.github.io/hp_dua'  # 지금은 GitHub 계정 주소로 공개 (2026-12-21 Tony). 도메인 연결 때 'https://www.clside.com'으로 바꾸고 CNAME 추가
EMAIL = 'with0CLSide@gmail.com'  # 2026-12-21 Tony가 알려준 회사 이메일 (적은 그대로)
MENU = [('services.html','Service','서비스'),('process.html','Process','절차'),('about.html','About','소개'),('contact.html','Contact','문의')]

def head(title, desc, extra_css=''):
    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Marcellus&family=Noto+Serif+KR:wght@400;500;700&display=swap">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@1.3.9/dist/web/static/pretendard-dynamic-subset.min.css">
<link rel="stylesheet" href="css/style.css">
<script>(function(c){{c.add('anim');if(matchMedia('(prefers-reduced-motion: reduce)').matches){{c.add('rm');return}}try{{if(!sessionStorage.getItem('clsIn')){{c.add('enter');sessionStorage.setItem('clsIn','1')}}}}catch(e){{}}}})(document.documentElement.classList)</script>
{('<style>'+extra_css+'</style>') if extra_css else ''}
</head>
'''

ON = ' class="on" aria-current="page"'  # 파이썬 3.11 이하 호환 (f-string 안 역슬래시 금지)
NEWTAG = ' <span class="new">NEW</span>'

def header(active, solid=False):
    links = ''.join(f'<a href="{h}"{ON if h==active else ""}>{en}</a>' for h,en,ko in MENU)
    big = ''.join(f'<a href="{h}">{en} <small>{ko}</small></a>' for h,en,ko in MENU)
    return f'''<!-- CLSide 시안 {VER} (화면 배지는 2026-12-21 Tony 요청으로 삭제) -->
<header{' class="solid"' if solid else ''}>
  <div class="wrap nav">
    <a class="logo" href="index.html" aria-label="씨엘사이드 메인"><img src="assets/symbol.png" alt=""><b>CLSide</b></a>
    <nav class="nav-links" aria-label="주 메뉴">{links}</nav>
    <div class="nav-right">
      <a class="btn btn-gold" href="contact.html#form">상담 신청</a>
      <button class="menu-btn" data-menu type="button" aria-label="전체 메뉴"><i></i>Menu</button>
    </div>
  </div>
</header>
<div class="overlay" id="overlay" role="dialog" aria-label="전체 메뉴">
  <div class="wrap">
    <div class="top"><a class="logo" href="index.html" style="color:var(--ivory)"><img src="assets/symbol.png" alt=""><b>CLSide</b></a><button class="menu-btn" data-menu type="button">닫기 ✕</button></div>
    <div class="overlay-grid">
      <div class="big"><h4>MENU</h4><a href="index.html">Main <small>메인</small></a>{big}</div>
      <div class="small"><h4>CONTACT</h4><a href="contact.html#form">상담 신청서 작성</a><a href="#">전화 <span class="empty">대표번호</span></a><a href="#">이메일 <span class="empty">이메일</span></a></div>
    </div>
  </div>
</div>
'''


# SNS 채널: 주소가 생기면 url만 채우면 됨 (비어 있으면 점선 표시)
SOCIAL = [
 ('instagram','인스타그ram'.replace('ram','램'),'',
  '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.3" cy="6.7" r="1" fill="currentColor" stroke="none"/>'),
 ('youtube','유튜브','',
  '<rect x="2.5" y="5.5" width="19" height="13" rx="4"/><path d="M10 9.2v5.6l4.8-2.8z" fill="currentColor" stroke="none"/>'),
 ('kakao','카카오톡 채널','',
  '<path d="M12 4.5c-4.7 0-8.5 2.9-8.5 6.5 0 2.3 1.6 4.3 3.9 5.5l-.8 3.2 3.6-2.3c.6.1 1.2.1 1.8.1 4.7 0 8.5-2.9 8.5-6.5S16.7 4.5 12 4.5z"/>'),
 ('telegram','텔레그램','',
  '<path d="M21 4.5L3 11.3l5.6 2 2 6.2 3.2-3.6 4.6 3.4z"/><path d="M8.6 13.3l9-6.3"/>'),
]
def social_links(cls='sns'):
    o=''
    for key,name,url,svg in SOCIAL:
        href = url or '#'
        extra = '' if url else ' data-empty title="'+name+' 주소 미입력"'
        tgt = ' target="_blank" rel="noopener"' if url else ''
        o += f'<a class="{cls}-i" href="{href}" aria-label="{name}"{extra}{tgt}><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round">{svg}</svg></a>'
    return f'<div class="{cls}">{o}</div>'

FOOT = '''<footer class="foot-min"><div class="wrap"><span>© 2025 CLSide Inc. All rights reserved.</span>''' + social_links() + '''</div></footer>

'''

def bg(prefix, hint):
    """메뉴별 배경 이미지. 파일이 없으면 자리표시(그라데이션)와 파일 경로 안내가 보인다."""
    return f'''<picture class="bgpic" data-prefix="{prefix}">
    <source media="(max-width:767px)" srcset="assets/images/{prefix}750_1334.webp">
    <source media="(max-width:1199px) and (orientation:portrait)" srcset="assets/images/{prefix}1536_2048.webp">
    <img src="assets/images/{prefix}1920_1080.webp" srcset="assets/images/{prefix}1920_1080.webp 1920w, assets/images/{prefix}2560_1440.webp 2560w" sizes="100vw" alt="">
  </picture>
  <div class="shade"></div>
  <span class="bg-hint">배경 이미지 자리 · assets/images/{prefix}가로_세로.webp · {hint}</span>'''

def page_hero(prefix, hint, label, title, lead=''):
    return f'''<section class="hero-bg">
  {bg(prefix, hint)}
  <div class="wrap hero-in">
    <span class="label">{label}</span>
    <h1>{title}</h1>
    {f'<p class="hero-lead">{lead}</p>' if lead else ''}
  </div>
</section>
'''

def page(name, title, desc, body, active, extra_css='', script='', solid=False):
    html = head(title, desc, extra_css) + '<body>\n' + header(active, solid) + '<main>\n' + body + '</main>\n' + FOOT + '<script src="js/common.js"></script>\n' + script + '</body>\n</html>\n'
    html = html.replace('assets/symbol.png','assets/logo/symbol.svg')
    html = html.replace('max-width:1080px','max-width:1199px').replace('max-width:640px','max-width:767px')
    html = html.replace('씨엘사이드 CLSide','CLSide').replace('씨엘사이드','CLSide')
    html = html.replace('<span class="empty">이메일</span>','<a href="mailto:'+EMAIL+'">'+EMAIL+'</a>')  # 2026-12-21 Tony 회사 이메일  # 2026-12-21 Tony: 사이트 표기는 CLSide로 통일
    _url = SITE_URL + '/' + ('' if name=='index.html' else name)
    _meta = (f'\n<link rel="canonical" href="{_url}">'
             '\n<link rel="icon" href="assets/favicon/favicon.ico" sizes="any">'
             '\n<link rel="icon" type="image/png" sizes="32x32" href="assets/favicon/favicon-32.png">'
             '\n<link rel="apple-touch-icon" href="assets/favicon/apple-touch-icon.png">'
             '\n<meta name="theme-color" content="#091428">'
             '\n<meta property="og:type" content="website">\n<meta property="og:site_name" content="CLSide">\n<meta property="og:locale" content="ko_KR">'
             f'\n<meta property="og:url" content="{_url}">\n<meta property="og:title" content="{title.replace("씨엘사이드 CLSide","CLSide").replace("씨엘사이드","CLSide")}">\n<meta property="og:description" content="{desc.replace("씨엘사이드","CLSide")}">'
             f'\n<meta property="og:image" content="{SITE_URL}/assets/ogimg/og-image.jpg">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">'
             '\n<meta name="twitter:card" content="summary_large_image">')
    html = html.replace('</title>', '</title>' + _meta, 1)
    (OUT/name).write_text(html)

def cut(src, start, end):
    i = src.index(start); j = src.index(end, i)
    return src[i:j]

SERVICES = [
 ('funding','자금 조달','사업에 필요한 돈을 구합니다.',['정부 정책자금 (운전자금·시설자금)','보증서를 활용한 은행 대출','투자 유치: IR 자료 준비, 투자사 연결'],'은행 한도가 찼거나, 설비·공장·사옥에 큰 돈이 필요한 기업','22억 공장 매입 · 시설자금 20억 실행'),
 ('cert','기업 인증','인증이 있으면 자금·세금·입찰에서 유리해집니다.',['벤처기업 · 이노비즈 · 메인비즈 인증','기업부설연구소 설립','특허 출원 · ISO 인증'],'정책자금 한도를 늘리거나 세제 혜택을 받고 싶은 기업','AI 특허등록 · 벤처기업 확인 후 사옥 20억'),
 ('gov','정부 지원사업','받을 수 있는 지원금과 바우처를 찾아 신청까지 돕습니다.',['창업 지원사업 (예비 ~ 도약 단계)','연구개발(R&amp;D) 과제','수출 지원 · 수출바우처','스마트공장 · 지자체 지원사업'],'어떤 지원사업이 있는지, 우리 회사가 대상인지 모르는 기업','TIPS 일반트랙 선정 · 시드투자 유치'),
 ('finance','재무·세무·노무','돈과 사람 관리의 위험을 줄입니다.',['가지급금 정리 · 부채비율 관리','개인사업자의 법인전환','고용지원금 · 노무 관리'],'회사가 커지면서 세금과 인사 문제가 복잡해진 기업','매출 70억 → 140억 성장 과정의 재무 구조 정비'),
 ('succession','가업승계·상속','회사와 재산을 다음 세대에 잘 넘겨 드립니다.',['누구에게, 언제, 어떻게 넘길지 승계 계획 세우기','상속세 · 증여세 부담 미리 계산하고 줄이기','자녀에게 회사 지분 넘기기','가업상속공제 등 세금 혜택 챙기기'],'대표가 은퇴를 앞두고 회사를 누구에게 어떻게 넘길지 고민하는 기업',None),
 ('insurance','보험·퇴직금 설계','대표와 회사에 생길 수 있는 위험에 미리 대비합니다.',['대표 퇴직금 계획과 임원 퇴직금 규정 정비','법인보험으로 대표의 갑작스러운 사고 · 질병 대비','직원 퇴직연금 도입 · 점검','지금 가입한 보험 점검과 정리'],'회사가 대표 한 사람에게 많이 기대고 있거나, 대표 퇴직금 준비가 안 된 기업',None),
 ('strategy','경영 전략','다음 성장의 방향을 함께 세웁니다.',['사업계획서 작성','조직 · 인사 체계 정비','신사업 · 마케팅 전략'],'새 사업을 시작하거나 조직을 키워야 하는 기업',None),
 ('ax','AX · AI 전환','AI로 일하는 방식을 바꿉니다.',['AX 진단: AI로 바꿀 수 있는 업무 찾기','AI 지원사업 연계 (AI 바우처 등)','업무 자동화 도입과 정착','임직원 AI 교육'],'반복 업무가 많고 인력은 부족한 기업',None),
]

# ---------- CSS 추가 ----------
css_add = '''
/* ===== v0.8: 메뉴 5개 헤더 + 메뉴별 배경 이미지 ===== */
.nav{grid-template-columns:auto 1fr auto;gap:40px}
.nav .logo{justify-self:start}
.nav-links{justify-self:end;display:flex;gap:36px;font-size:15px;font-weight:600;letter-spacing:.02em;opacity:1}
.nav-links a{position:relative;padding:6px 0;opacity:.85}
.nav-links a:hover,.nav-links a.on{opacity:1}
.nav-links a.on::after{content:"";position:absolute;left:0;right:0;bottom:-2px;height:1.5px;background:var(--gold)}
.nav-right{gap:12px}
.nav-right .menu-btn{display:none}
.overlay .big a small{font-family:var(--sans);font-size:15px;color:var(--gold-soft);margin-left:10px}

.hero-bg{position:relative;height:800px;color:var(--ivory);display:flex;align-items:flex-end;overflow:hidden;
  background:radial-gradient(900px 500px at 75% 20%,rgba(203,163,88,.10),transparent 60%),linear-gradient(160deg,#1A2A48 0%,#0B1730 55%,#060E1E 100%)}
.hero-bg .bgpic,.hero-bg .bgpic img{position:absolute;inset:0;width:100%;height:100%}
.hero-bg .bgpic img{object-fit:cover}
.hero-bg .shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(9,20,40,.55),rgba(9,20,40,.35) 40%,rgba(9,20,40,.85))}
.hero-bg .bg-hint{display:none;position:absolute;right:18px;left:18px;text-align:right;top:96px;font-size:11px;letter-spacing:.06em;color:rgba(229,208,155,.55);z-index:2}
.hero-bg.noimg .bgpic{display:none}
.hero-bg.noimg .bg-hint{display:block}
.hero-bg .hero-in{position:relative;z-index:2;width:100%;padding-bottom:80px}
.hero-bg .label{color:var(--gold-soft);display:block;margin-bottom:24px}
.hero-bg h1{font-family:var(--serif);font-weight:500;font-size:clamp(40px,5.6vw,80px);line-height:1.2;letter-spacing:-.03em}
.hero-bg h1 em{font-style:normal;color:var(--gold)}
.hero-lead{color:#C9CDD6;font-size:18px;max-width:620px;margin-top:24px}
.hero-bg.solid{background:var(--ivory);color:var(--navy);height:auto;padding-top:200px}
.hero-bg.solid .label{color:var(--ink-3)}
.hero-bg.solid .hero-in{padding-bottom:24px}
.hero-bg.solid .hero-lead{color:var(--ink-2)}
.season{display:inline-flex;align-items:center;gap:10px;font-size:14px;color:var(--gold-soft);margin-bottom:18px}
.season::before{content:"";width:28px;height:1px;background:var(--gold)}

footer.foot-min{padding:32px 0;font-size:13px;letter-spacing:.02em}
footer.foot-min .wrap{display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap}
.sns{display:flex;gap:6px}
.sns-i{width:34px;height:34px;display:grid;place-items:center;border-radius:50%;color:#AEB4C2;transition:.2s}
.sns-i svg{width:18px;height:18px}
.sns-i:hover{color:var(--gold);background:rgba(203,163,88,.1)}
.sns-i[data-empty]{outline:1px dashed rgba(229,208,155,.35);outline-offset:-2px}
.sns-light .sns-i{color:var(--ink-2)}
.sns-light .sns-i[data-empty]{outline-color:var(--platinum)}
@media (max-width:767px){footer.foot-min .wrap{justify-content:center;flex-direction:column-reverse}}

/* Service 상세 */
.sd{display:grid;grid-template-columns:120px 1fr 1fr;gap:56px;padding:88px 0;border-top:1px solid var(--line);scroll-margin-top:90px}
.sd:first-child{border-top:1px solid var(--navy)}
.sd .no{font-family:var(--serif);font-size:56px;color:transparent;-webkit-text-stroke:1px var(--gold);line-height:1}
.sd h2{font-family:var(--serif);font-weight:500;font-size:40px;letter-spacing:-.02em;display:flex;align-items:center;gap:14px}
.sd .one{font-size:19px;color:var(--ink-2);margin-top:14px}
.sd .for{margin-top:28px;font-size:15px;color:var(--ink-2);padding-left:14px;border-left:2px solid var(--gold)}
.sd .for b{display:block;color:var(--ink);font-size:13px;letter-spacing:.06em;margin-bottom:2px}
.sd ul{list-style:none;border-top:1px solid var(--line)}
.sd li{padding:16px 0;border-bottom:1px solid var(--line);font-size:16px;display:flex;gap:12px}
.sd li::before{content:"—";color:var(--gold)}
.sd .case-mini{margin-top:24px;padding:20px 22px;background:var(--ivory-2);font-size:15px}
.sd .case-mini span{display:block;font-size:12px;letter-spacing:.14em;color:var(--ink-3);margin-bottom:4px}
.sd .go{margin-top:28px;display:inline-block}
.svc-jump{display:flex;flex-wrap:wrap;gap:8px;margin-top:40px}
.svc-jump a{padding:10px 18px;border:1px solid rgba(251,251,249,.3);border-radius:999px;font-size:14px}
.svc-jump a:hover{border-color:var(--gold-soft);color:var(--gold-soft)}

/* Process 상세 */
.pd{display:grid;grid-template-columns:160px 1fr 1fr;gap:56px;padding:72px 0;border-top:1px solid var(--line)}
.pd:first-child{border-top:1px solid var(--navy)}
.pd .no{font-family:var(--serif);font-size:72px;color:transparent;-webkit-text-stroke:1px var(--gold);line-height:1}
.pd h2{font-family:var(--serif);font-weight:500;font-size:34px}
.pd .time{display:inline-block;margin-top:14px;font-size:13px;font-weight:600;color:var(--navy);background:var(--ivory-2);padding:5px 12px;border-radius:999px}
.pd p{color:var(--ink-2);font-size:16px}
.pd .get{margin-top:18px;font-size:15px}
.pd .get b{display:block;font-size:12px;letter-spacing:.14em;color:var(--ink-3);margin-bottom:4px}
.faq details{border-bottom:1px solid var(--line);padding:24px 0}
.faq summary{list-style:none;cursor:pointer;font-family:var(--serif);font-size:21px;display:flex;justify-content:space-between;gap:16px}
.faq summary::after{content:"+";color:var(--gold);font-size:26px;line-height:1}
.faq details[open] summary::after{content:"−"}
.faq details p{color:var(--ink-2);margin-top:12px;max-width:760px}
.faq-grid{display:grid;grid-template-columns:.7fr 1.3fr;gap:80px}

/* Contact: 오시는 길 */
.map{aspect-ratio:16/7;background:repeating-linear-gradient(45deg,var(--ivory-2) 0 14px,#EEEBE2 14px 28px);display:grid;place-items:center;color:var(--ink-3);font-size:14px;margin-top:40px;border:1px solid var(--line)}
.loc{display:grid;grid-template-columns:repeat(3,1fr);margin-top:32px;border-top:1px solid var(--line)}
.loc div{padding:24px 24px 24px 0}
.loc b{display:block;font-size:12px;letter-spacing:.14em;color:var(--ink-3);margin-bottom:6px}


/* AX 아코디언 (ref/prd.md 반응형 규칙): PC·태블릿은 세로 패널 4개를 가로로, 펼친 칸만 넓어짐 / 모바일은 위아래로 쌓아 하나씩 펼침 */
.acc{display:flex;gap:12px;height:440px;margin-top:72px}
.acc-p{position:relative;flex:1;min-width:0;border:1px solid var(--line-d);background:rgba(255,255,255,.03);overflow:hidden;cursor:pointer;transition:flex .5s ease,background .3s;text-align:left;color:var(--ivory);display:block;padding:0}
.acc-p.open{flex:3.2;background:rgba(203,163,88,.08);border-color:rgba(203,163,88,.4);cursor:default}
.acc-p .no{position:absolute;left:24px;top:24px;font-family:var(--serif);color:var(--gold);font-size:15px}
.acc-p .vt{position:absolute;left:24px;bottom:28px;font-family:var(--serif);font-size:22px;writing-mode:vertical-rl;letter-spacing:.08em;transition:opacity .3s}
.acc-p .body{position:absolute;left:32px;right:32px;bottom:32px;opacity:0;transform:translateY(10px);transition:opacity .4s .15s,transform .4s .15s;pointer-events:none}
.acc-p.open .vt{opacity:0}
.acc-p.open .body{opacity:1;transform:none}
.acc-p h3{font-family:var(--serif);font-weight:500;font-size:30px;margin-bottom:12px}
.acc-p p{color:#C9CDD6;font-size:16px;max-width:440px}
@media (max-width:767px){
  .acc{flex-direction:column;height:auto;gap:8px;margin-top:48px}
  .acc-p{flex:none!important;padding:20px 22px;cursor:pointer}
  .acc-p .no{position:static;display:inline-block;margin-right:12px}
  .acc-p .vt{position:static;writing-mode:horizontal-tb;font-size:20px;display:inline;opacity:1!important}
  .acc-p .body{position:static;opacity:1;transform:none;max-height:0;overflow:hidden;transition:max-height .4s}
  .acc-p.open .body{max-height:240px;margin-top:12px}
  .acc-p .body h3{display:none}
}
@media (max-width:1080px){
  .nav-links{display:none}
  .nav-right .menu-btn{display:inline-flex}
  .sd,.pd{grid-template-columns:1fr;gap:24px}
  .faq-grid{grid-template-columns:1fr;gap:32px}
}
@media (max-width:767px){
  .hero-bg{height:min(800px,90vh)}
  .hero-bg.solid{height:auto;padding-top:140px}
  .hero-bg .hero-in{padding-bottom:48px}
  .nav-right .btn{display:none}
  .loc{grid-template-columns:1fr}
}
/* v2.1 로고 글자: Marcellus + 둘레 선 .026em (Tony 선택 5-2, 2026-12-21) */
.logo b{font-family:'Marcellus',var(--serif);font-weight:400;letter-spacing:.05em;-webkit-text-stroke:.026em currentColor;paint-order:stroke fill}
.cnt{font-style:normal;font-variant-numeric:tabular-nums}
/* v1.9 Why CLSide: 큰 문장 한 줄 + 아래 작은 문장 */
.statement p.big span{display:block;font-size:clamp(17px,1.6vw,22px);line-height:1.8;letter-spacing:-.01em;color:var(--ink-2);max-width:680px;margin:24px 0 0;word-break:keep-all}
/* v2.7 AX 아코디언 칸마다 사진 (네이비로 덮어 글자가 읽히게) */
.acc-p .ph{position:absolute;inset:0;background-position:center;background-size:cover;filter:grayscale(.35);opacity:.35;transition:opacity .5s,transform .8s}
.acc-p .ph::after{content:"";position:absolute;inset:0;background:linear-gradient(to top,rgba(9,20,40,.95) 12%,rgba(9,20,40,.55) 55%,rgba(9,20,40,.35))}
.acc-p:hover .ph{opacity:.5}
.acc-p.open .ph{opacity:.75;transform:scale(1.03)}
.acc-p .no,.acc-p .vt,.acc-p .body{z-index:1}
@media (max-width:767px){.acc-p .no,.acc-p .vt,.acc-p .body{position:relative;left:auto;right:auto;top:auto;bottom:auto}.acc-p .ph::after{background:linear-gradient(to right,rgba(9,20,40,.92) 30%,rgba(9,20,40,.6))}.acc-p.open .ph{opacity:.55}}
/* v2.6 섹션 라벨은 쓴 그대로 표시 (CLSide가 CLSIDE로 바뀌지 않게, 2026-12-21 Tony) */
.label{text-transform:none;letter-spacing:.12em;font-size:13px}
/* v3.1→3.3 메인 Process를 흰색으로 (AX 네이비와 구분, 2026-12-21 Tony) */
.process{background:linear-gradient(rgba(255,255,255,.88),rgba(255,255,255,.9)),url(assets/images/process_1920_1080.webp) center/cover no-repeat;color:var(--ink);min-height:800px;padding:0;display:flex;align-items:center}
.process > .wrap{width:100%;padding-top:120px;padding-bottom:120px}
@media (min-width:1921px){.process{background-image:linear-gradient(rgba(255,255,255,.88),rgba(255,255,255,.9)),url(assets/images/process_2560_1440.webp)}}
@media (max-width:767px){.process{background-image:linear-gradient(rgba(255,255,255,.88),rgba(255,255,255,.9)),url(assets/images/process_750_1334.webp);min-height:min(800px,90vh)}.process > .wrap{padding-top:96px;padding-bottom:96px}}
@media (min-width:768px) and (max-width:1199px){.process > .wrap{padding-top:80px;padding-bottom:80px}}
/* v4.6 메인 Process: Process 페이지 사진을 흰색으로 옅게 덮어 깔기, 높이 규칙 적용 (2026-12-21 Tony) */
.process .steps{border-top-color:var(--line)}
.process .st p{color:var(--ink-2)}
.process .label.gold{color:#A8823A}
.process .st .no{-webkit-text-stroke:1px #B8893F}
/* v3.6 About 페이지: 로고 글꼴로 쓴 CLSide (Core Values 제목) */
#vision{border-top:0;padding-top:24px}  /* Vision & Mission 소제목 바로 아래 선 없앰 (2026-12-21 Tony) */
.wm{font-family:'Marcellus',var(--serif);font-weight:400;letter-spacing:.03em;-webkit-text-stroke:.026em currentColor;paint-order:stroke fill}
/* v4.3 메인 About 배경: About 페이지 상단과 같은 사진 + 네이비 덮개 (2026-12-21 Tony) */
.about-bg{position:relative;color:var(--ivory);background:linear-gradient(90deg,rgba(9,20,40,.88) 0%,rgba(9,20,40,.7) 60%,rgba(9,20,40,.55)),url(assets/images/about_1920_1080.webp) center/cover no-repeat;padding:160px 0}
.about-bg .label{color:var(--gold-soft)}
/* v4.5 배경 사진 섹션 높이 규칙 (PRD 4.5·8.1): PC·태블릿 800px, 모바일 min(800px,90vh) */
.about-bg{height:800px;padding:0;display:flex;align-items:center}
.about-bg > .wrap{width:100%}
@media (max-width:767px){.about-bg{height:min(800px,90vh);padding:0}}
.svc-sec{min-height:800px}
.about-bg .lead{color:#C9CDD6}
.about-bg + .contact{padding-top:120px!important}
@media (max-width:767px){.about-bg + .contact{padding-top:80px!important}}
@media (min-width:1921px){.about-bg{background-image:linear-gradient(90deg,rgba(9,20,40,.88) 0%,rgba(9,20,40,.7) 60%,rgba(9,20,40,.55)),url(assets/images/about_2560_1440.webp)}}
@media (max-width:767px){.about-bg{background-image:linear-gradient(rgba(9,20,40,.8),rgba(9,20,40,.85)),url(assets/images/about_750_1334.webp);padding:110px 0}}
/* v4.7 Contact 첫 화면 사진 (2026-12-21 Tony 1번 선택), 연락처 줄은 사진 아래 띠로 */
.c-side{margin-top:40px;border-top:1px solid var(--line)}
.c-side > div{display:flex;flex-direction:column;gap:10px;padding:20px 0;border-bottom:1px solid var(--line)}
.c-side b{font-size:13px;color:var(--ink-3);font-weight:600;letter-spacing:.06em}
.c-side .empty{align-self:flex-start}
/* v4.9 간단 신청서 안내 문구 */
.sf-err{min-height:22px;font-size:14px;color:#B4552D;margin:-8px 0 14px}
/* v5.2 Contact 첫 화면: 큰 제목 두 줄 + 큰 이메일 + 회사 한 줄 (Tony 레퍼런스, 왼쪽 정렬) */
.c-hero2 h1{font-weight:600;font-size:clamp(34px,4.6vw,64px);line-height:1.3}
.c-mail{display:inline-block;margin-top:44px;font-size:clamp(24px,3.2vw,44px);font-weight:600;letter-spacing:-.01em;color:var(--ivory);border-bottom:2px solid rgba(251,251,249,.55);padding-bottom:6px;transition:.25s;word-break:break-all}
.c-mail:hover{color:var(--gold-soft);border-color:var(--gold-soft)}
.c-co{margin-top:22px;font-size:15px;color:#C9CDD6;letter-spacing:.02em}
/* v5.5 모바일 하단 고정 바(전화 상담/무료 상담 신청) 삭제 (2026-12-21 Tony) → 바 자리 여백도 없앰 */
@media (max-width:767px){body{padding-bottom:0}.mbar{display:none!important}}
/* v5.6 메인 Contact = Contact 페이지 첫 화면과 같은 사진 블록 + 아래 간단 신청서 */
.m-chero{margin-top:100px}
@media (max-width:767px){.m-chero{margin-top:56px}}
.m-cform{padding:120px 0!important;scroll-margin-top:80px}
@media (max-width:767px){.m-cform{padding:80px 0!important}}
/* v5.8 애니메이션 (2026-12-21 Tony): 과하지 않게. 움직임 줄이기 설정이면 html.anim이 없어 모두 꺼짐 */
@keyframes heroZoom{from{transform:scale(1.08)}to{transform:scale(1)}}
@keyframes heroUp{from{opacity:0;transform:translateY(28px)}to{opacity:1;transform:none}}
.anim .hero-bg:not(.m-chero) .bgpic{animation:heroZoom 2.8s cubic-bezier(.2,.6,.2,1) both}
.anim .hero-bg:not(.m-chero) .hero-in > *:not(.hero-grid):not(h1),.anim .hero-bg:not(.m-chero) .hero-grid > *:not(h1){animation:heroUp 1.1s cubic-bezier(.2,.6,.2,1) both}
.anim .hero-bg:not(.m-chero) .hero-in > :nth-child(1){animation-delay:.15s}
.anim .hero-bg:not(.m-chero) .hero-in > :nth-child(2),.anim .hero-grid > :nth-child(1){animation-delay:.3s}
.anim .hero-bg:not(.m-chero) .hero-in > :nth-child(3),.anim .hero-grid > :nth-child(2){animation-delay:.5s}
.anim .hero-bg:not(.m-chero) .hero-in > :nth-child(n+4){animation-delay:.65s}
.hero-bg .bgpic img{will-change:transform}
.rv{transition:opacity 1s cubic-bezier(.2,.6,.2,1),transform 1s cubic-bezier(.2,.6,.2,1)}
/* 메뉴 밑줄 */
.nav-links a{position:relative}
.nav-links a::after{content:'';position:absolute;left:0;right:0;bottom:-6px;height:1px;background:currentColor;transform:scaleX(0);transform-origin:right;transition:transform .35s ease}
.nav-links a:hover::after,.nav-links a.on::after{transform:scaleX(1);transform-origin:left}
/* 버튼: 살짝 떠오름 */
.anim .btn{transition:background .25s,color .25s,border-color .25s,transform .25s,box-shadow .25s}
.anim .btn:hover{transform:translateY(-2px);box-shadow:0 10px 24px -12px rgba(9,20,40,.45)}
/* 메인 서비스 카드: 위쪽 금색 선이 그어짐 */
.svc-list .svc{position:relative}
.svc-list .svc::after{content:'';position:absolute;left:0;top:-1px;height:2px;width:100%;background:var(--gold);transform:scaleX(0);transform-origin:left;transition:transform .5s cubic-bezier(.2,.6,.2,1)}
.svc-list .svc:hover::after{transform:scaleX(1)}
/* 이메일 링크 밑줄 */
.c-mail{background:linear-gradient(var(--gold-soft),var(--gold-soft)) left bottom/0 2px no-repeat;transition:color .25s,border-color .25s,background-size .45s}
.c-mail:hover{background-size:100% 2px}
/* v6.0 애니메이션 더 많이 (2026-12-22 Tony "좀 더 많이 넣어 주었으면"). 동작 줄이기 설정(.rm)이면 움직임 없이 서서히 나타나기만 */
/* 첫 방문 막: 아이보리 화면에 로고가 잠깐 보였다가 위로 걷힘 (한 번 방문에 한 번) */
@keyframes curtainUp{0%{transform:none}100%{transform:translateY(-100%)}}
@keyframes logoIn{0%{opacity:0;transform:translateY(14px) scale(.92)}100%{opacity:1;transform:none}}
@keyframes logoOut{to{opacity:0;transform:translateY(-30px)}}
.enter body::before{content:'';position:fixed;inset:0;z-index:300;background:var(--ivory);animation:curtainUp .9s .75s cubic-bezier(.76,0,.24,1) forwards;pointer-events:none}
.enter body::after{content:'';position:fixed;left:50%;top:50%;width:92px;height:70px;margin:-35px 0 0 -46px;z-index:301;background:url(assets/logo/symbol.svg) center/contain no-repeat;animation:logoIn .5s .05s ease both,logoOut .45s .7s ease forwards;pointer-events:none}
.enter .hero-bg .bgpic,.enter .hero-in > *,.enter .hero-grid > *{animation-delay:.95s!important}
/* 다른 페이지로 갈 때: 화면이 살짝 흐려지며 넘어감 */
@keyframes pageIn{from{opacity:0}to{opacity:1}}
.anim:not(.enter) body{animation:pageIn .5s ease both}
.leaving body{opacity:0;transition:opacity .32s ease}
/* 위쪽 금색 진행 막대 */
.prog{position:fixed;top:0;left:0;right:0;height:2px;background:var(--gold);transform-origin:left;transform:scaleX(0);z-index:120;pointer-events:none}
/* 헤더: 내려갈 때 숨고, 올라갈 때 나타남 */
.anim header{transition:background .3s,border-color .3s,transform .45s cubic-bezier(.2,.7,.1,1)}
.anim header.hide{transform:translateY(-100%)}
/* 큰 제목: 줄마다 아래에서 밀려 올라옴 */
.ln{display:block;overflow:hidden;padding-bottom:.12em;margin-bottom:-.12em}
.lni{display:block}
.anim .lm .lni{transform:translateY(108%);transition:transform 1.15s cubic-bezier(.2,.7,.1,1)}
.anim .lm.in .lni{transform:none}
.anim .lm .ln:nth-child(2) .lni{transition-delay:.12s}
.anim .lm .ln:nth-child(3) .lni{transition-delay:.24s}
.anim .hero-bg .lm .ln:nth-child(1) .lni{transition-delay:.25s}
.anim .hero-bg .lm .ln:nth-child(2) .lni{transition-delay:.4s}
.enter .hero-bg .lm .ln:nth-child(1) .lni{transition-delay:1.05s}
.enter .hero-bg .lm .ln:nth-child(2) .lni{transition-delay:1.2s}
/* 섹션 라벨: 앞에 금색 선이 그어지며 나타남 */
.anim .label.lbl::before{content:'';display:inline-block;vertical-align:middle;width:0;height:1px;background:var(--gold);margin-right:0;transition:width .8s .1s cubic-bezier(.2,.7,.1,1),margin .8s .1s}
.anim .label.lbl.in::before{width:28px;margin-right:12px}
.anim .label.lbl{opacity:0;transition:opacity .8s}
.anim .label.lbl.in{opacity:1}
/* 사진 칸: 아래에서 위로 걷히며 나타남 */
.anim .acc.rv,.anim .brand-mark.rv{opacity:1;transform:none;clip-path:inset(100% 0 0 0);transition:clip-path 1.3s cubic-bezier(.7,0,.2,1)}
.anim .acc.rv.in,.anim .brand-mark.rv.in{clip-path:inset(0)}
/* 단계·서비스 번호: 조금 늦게 옆에서 들어옴 */
.anim .rv .no{opacity:0;transform:translateX(-18px);transition:opacity .9s .25s,transform .9s .25s cubic-bezier(.2,.7,.1,1)}
.anim .rv.in .no{opacity:1;transform:none}
/* 떠오르는 거리 크게 */
.anim .rv{transform:translateY(44px)}
.anim .rv.in{transform:none}
/* 버튼: 빛이 한 번 지나감 */
.anim .btn{position:relative;overflow:hidden;isolation:isolate}
.anim .btn::after{content:'';position:absolute;top:0;bottom:0;left:-70%;width:45%;background:linear-gradient(100deg,transparent,rgba(255,255,255,.45),transparent);transform:skewX(-20deg);transition:left .7s ease;z-index:-1;pointer-events:none}
.anim .btn:hover::after{left:130%}
/* 메인 서비스 카드: 떠오름 + 그림자 + 번호 금색 */
.anim .svc-list .svc{transition:transform .45s cubic-bezier(.2,.7,.1,1),box-shadow .45s,background .3s,padding .3s}
.anim .svc-list .svc:hover{transform:translateY(-8px);box-shadow:0 22px 40px -24px rgba(9,20,40,.45);z-index:2}
.svc-list .svc:hover .no{color:var(--gold)}
/* 서비스 상세 줄: 마우스를 올리면 번호가 금색으로 채워짐 */
.sd .no{transition:color .4s}
.sd:hover .no{color:var(--gold)}
/* 사진 배경 섹션: PC에서 배경이 고정된 채 글이 지나감 */
@media (min-width:1200px) and (hover:hover){.anim:not(.rm) .svc-sec,.anim:not(.rm) .about-bg,.anim:not(.rm) .process{background-attachment:fixed}}
/* 메인 첫 화면 아래 스크롤 안내 */
.scroll-cue{position:absolute;right:max(24px,calc((100vw - 1176px)/2));bottom:36px;z-index:3;display:flex;flex-direction:column;align-items:center;gap:12px;color:var(--gold-soft);font-size:11px;letter-spacing:.24em}
.scroll-cue i{position:relative;display:block;width:1px;height:64px;background:rgba(229,208,155,.25);overflow:hidden}
.scroll-cue i::after{content:'';position:absolute;left:0;top:-40%;width:1px;height:40%;background:var(--gold-soft);animation:cue 1.8s cubic-bezier(.6,0,.4,1) infinite}
@keyframes cue{to{top:100%}}
@media (max-width:767px){.scroll-cue{display:none}}
/* 입력칸: 누르면 밑줄이 금색으로 */
.f input,.f textarea{transition:border-color .3s}
.f input:focus,.f textarea:focus{border-color:var(--gold)!important;outline:none}
/* 동작 줄이기: 움직임은 빼고 서서히 나타나기만 */
.rm .rv,.rm .rv.in,.rm .lm .lni,.rm .rv .no{transform:none!important}
.rm .acc.rv,.rm .brand-mark.rv{clip-path:none!important;opacity:0;transition:opacity 1s}
.rm .acc.rv.in,.rm .brand-mark.rv.in{opacity:1}
.rm .hero-bg .bgpic{animation:none!important}
.rm .hero-in > *,.rm .hero-grid > *{animation-name:pageIn!important}
.rm .scroll-cue i::after{animation:none}
.rm header.hide{transform:none}
/* v2.4 메인 Service 배경을 Why CLSide(아이보리)와 다른 웜 아이보리로 */
.svc-sec{background:linear-gradient(rgba(243,241,234,.86),rgba(243,241,234,.9)),url(assets/images/service_1920_1080.webp) center/cover no-repeat}
@media (min-width:1921px){.svc-sec{background-image:linear-gradient(rgba(243,241,234,.86),rgba(243,241,234,.9)),url(assets/images/service_2560_1440.webp)}}
@media (max-width:767px){.svc-sec{background-image:linear-gradient(rgba(243,241,234,.86),rgba(243,241,234,.9)),url(assets/images/service_750_1334.webp)}}
/* v4.4 메인 Service에 Service 페이지 사진을 옅게 깔아 아래 AX(네이비)와 구분 유지 (2026-12-21 Tony) */
.svc-sec .svc-list .svc{background:var(--ivory)}
.svc-sec .svc-list .svc:hover{background:#fff}
/* v2.3 모든 섹션 왼쪽 정렬로 통일 (2026-12-21, Tony) */
.statement{text-align:left}
.statement p.big{margin:28px 0 0}
.fig{padding:40px 24px 0 32px}.fig:first-child{padding-left:0}
@media (max-width:1199px){.fig{padding-left:24px}.fig:first-child{padding-left:0}}
@media (max-width:767px){.fig,.fig:first-child{padding:28px 0}}
/* v1.7 메인 서비스 8개: PC 4×2, 태블릿 2×4, 모바일 1줄 */
.svc-list{display:grid;grid-template-columns:repeat(4,1fr);border-top:1px solid var(--navy);border-left:1px solid var(--line)}
.svc-list .svc{display:flex;flex-direction:column;align-items:flex-start;gap:14px;padding:32px 28px 28px;border-right:1px solid var(--line);border-bottom:1px solid var(--line);min-height:290px}
.svc-list .svc h3{font-size:24px;flex-wrap:wrap}
.svc-list .svc p{flex:1;font-size:14.5px}
.svc-list .svc .go{align-self:flex-end}
.svc-list .svc:hover{padding-left:28px;background:var(--ivory-2)}
@media (max-width:1199px){.svc-list{grid-template-columns:repeat(2,1fr)}.svc-list .svc{min-height:240px}}
@media (max-width:767px){.svc-list{grid-template-columns:1fr}.svc-list .svc{min-height:0;padding:24px 20px;gap:10px}.svc-list .svc h3{font-size:22px}}
'''
style = (OUT/'css'/'style.css').read_text().replace('url(../assets/','url(assets/')
style = style.split('/* ===== v0.8')[0].rstrip() + '\n' + css_add
style = style.replace('max-width:1080px','max-width:1199px').replace('max-width:640px','max-width:767px')
(OUT/'css'/'style.css').write_text(style.replace('url(assets/','url(../assets/'))

# ---------- common.js ----------
(OUT/'js'/'common.js').write_text('''// 헤더: 배경 영역을 지나면 아이보리 배경으로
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
    h.innerHTML=h.innerHTML.split(/<br\\s*\\/?>/i).map(x=>'<span class="ln"><span class="lni">'+x.trim()+'</span></span>').join('');h.classList.add('lm')});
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
''')

# ---------- index.html ----------
statement = cut(old_index, '<!-- STATEMENT -->', '<!-- SERVICES -->').replace('<b>18<sup>년</sup></b>','<b><em class="cnt" data-to="2">2</em><sup>년</sup></b>').replace('<b>1,800<sup>+</sup></b>','<b><em class="cnt" data-to="87">87</em><sup>+</sup></b>').replace('<b>60<sup>+</sup></b>','<b><em class="cnt" data-to="14">14</em><sup>+</sup></b>').replace('심사 기준을 아는 사람이 준비하면 결과가 달라집니다. <span>씨엘사이드는 심사하는 자리의 시선으로, 대표가 내려야 할 결정을 함께 검토합니다.</span>','대표님, 혼자가 아닙니다. <span>좋은 날도 막막한 날도, 씨엘사이드가 곁에 있습니다. 어려운 말 대신 대표님의 언어로 이야기하고, 일이 끝난 뒤에도 다음 고민을 함께 나누는 오랜 친구가 되겠습니다.</span>')
svc_rows = ''.join(f'      <a class="svc" href="services.html#{k}"><span class="no">0{i+1}</span><h3>{t}{NEWTAG if k=="ax" else ""}</h3><p>{one} {", ".join(re.sub(r":.*","",x) for x in items[:3])}</p><span class="go">→</span></a>\n' for i,(k,t,one,items,_,_) in enumerate(SERVICES))
services_sec = f'''<!-- SERVICE -->
<section id="services" class="svc-sec">
  <div class="wrap">
    <div class="svc-head">
      <div><span class="label">Service</span><h2 class="h2" style="margin-top:18px">기업 성장에 필요한<br><em class="cnt" data-to="8">8</em>가지 전문 분야</h2></div>
      <p class="lead">세무법인·노무법인·특허법률사무소·법무사가 한 팀으로 움직입니다. 분야마다 다른 업체를 찾아다닐 필요가 없습니다.</p>
    </div>
    <div class="svc-list">
{svc_rows}    </div>
  </div>
</section>

'''
ax = cut(old_index, '<!-- AX -->', '<!-- CASES -->').replace('정책자금과 인증으로','자금 조달과 기업 인증으로')
ax = re.sub(r'\s*<div class="ax-flow[^\n]*</div>', '', ax)  # 2026-12-21 Tony: 흐름 문구 삭제
AXI=[('AX 진단','업무 흐름을 보고 AI로 바꿀 수 있는 지점과 기대 효과를 정리합니다.'),('지원사업 연계','AI 바우처, 스마트공장, 데이터 바우처 등 정부 지원사업으로 도입 비용을 줄입니다.'),('업무 자동화','문서·회계·고객응대 등 반복 업무에 AI 도구를 도입하고 정착시킵니다.'),('임직원 AI 교육','대표·임원부터 실무자까지, 바로 쓰는 AI 활용 교육을 운영합니다.')]
acc='<div class="acc" role="tablist">'+''.join(f'<button type="button" class="acc-p{" open" if i==0 else ""}" aria-expanded="{"true" if i==0 else "false"}"><span class="ph" style="background-image:url(assets/images/ax_{i+1}_1200_880.webp)" aria-hidden="true"></span><span class="no">0{i+1}</span><span class="vt">{t}</span><div class="body"><h3>{t}</h3><p>{d}</p></div></button>' for i,(t,d) in enumerate(AXI))+'</div>'
ax = re.sub(r'<div class="ax-grid">.*?</div>\n    </div>\n', acc+'\n', ax, count=1, flags=re.S)
cases = cut(old_index, '<!-- CASES -->', '<!-- DIAGNOSIS -->').replace('<a class="link-u" href="#">전체 사례 보기 →</a>','')
# 2026-12-21 Tony: Success Case는 지우지 말고 주석으로 숨김. 되살리려면 SHOW_CASES = True
SHOW_CASES = False
if not SHOW_CASES:
    _c = cases.replace('<!-- CASES -->','').replace('--','&#45;&#45;')
    cases = '<!-- CASES (숨김: 2026-12-21 Tony 요청, build.py의 SHOW_CASES = True로 되살림)\n' + _c.strip() + '\n-->\n\n'
diag = cut(old_index, '<!-- DIAGNOSIS -->', '<!-- PROCESS -->').replace('href="consult.html"','href="contact.html#form"')
proc = cut(old_index, '<!-- PROCESS -->', '<!-- ABOUT TEASER -->').replace('''    </div>
  </div>
</section>''','''    </div>
  </div>
</section>''',1)
about_t = cut(old_index, '<!-- ABOUT TEASER -->', '<!-- CONTACT -->')
about_t = re.sub(r'(<span class="label[^>]*>)About [^<]*(</span>)', r'\1About\2', about_t, count=1).replace('<section id="about">','<section id="about" class="about-bg">',1).replace('    <a class="link-u" href="about.html">비전 · 미션 자세히 보기 →</a>\n','')  # 2026-12-21 Tony: 링크 삭제  # 2026-12-21 Tony: 라벨은 About 한 단어
contact_t = cut(old_index, '<!-- CONTACT -->', '</main>').replace('href="consult.html"','href="contact.html#form"').replace('<span>재무·세무·노무</span></label>','<span>재무·세무·노무</span></label><label><input type="checkbox"><span>가업승계·상속</span></label><label><input type="checkbox"><span>보험·퇴직금 설계</span></label>')
# 2026-12-21 Tony: 상담 신청서는 이름·이메일·연락처만. 3단계 신청서와 메인 긴 신청서는 지우지 말고 주석으로 숨김. 되살리려면 SHOW_FULL_FORM = True
SHOW_FULL_FORM = False
def _svc_fields(pfx):
    names=[t.replace(' · ','·') if t.startswith('AX')==False else 'AX·AI 전환' for _,t,*_ in SERVICES]+['기타']
    chips=''.join(f'<label><input type="checkbox" name="{pfx}svc" value="{n}"><span>{n}</span></label>' for n in names)
    return (f'      <div class="f"><label>관심 분야 <small style="color:var(--ink-3);font-weight:400">(선택, 여러 개 가능)</small></label><div class="chips">{chips}</div></div>\n'
            f'      <div class="f"><label for="{pfx}msg">문의 내용 <small style="color:var(--ink-3);font-weight:400">(선택)</small></label><textarea id="{pfx}msg" rows="4" placeholder="궁금한 점이나 상황을 편하게 적어주세요."></textarea></div>\n')
def _hide(html, tag):
    return '<!-- ' + tag + ' (숨김: 2026-12-21 Tony 요청, build.py의 SHOW_FULL_FORM = True로 되살림)\n' + html.replace('--','&#45;&#45;') + '\n-->\n'
if not SHOW_FULL_FORM:
    _fi = contact_t.index('    <form onsubmit='); _fj = contact_t.index('</form>', _fi) + len('</form>')
    _old_form = contact_t[_fi:_fj]
    _new_form = """    <form id="mf" novalidate>
      <div class="f"><label for="n">이름 <i>*</i></label><input id="n" required autocomplete="name"></div>
      <div class="f"><label for="e">이메일 <i>*</i></label><input id="e" type="email" required autocomplete="email" placeholder="name@company.com"></div>
      <div class="f"><label for="p">연락처 <i>*</i></label><input id="p" type="tel" required autocomplete="tel" placeholder="010-0000-0000"></div>
""" + _svc_fields("m-") + """      <input class="hp" tabindex="-1" autocomplete="off" aria-hidden="true" name="website">
      <label class="agree"><input type="checkbox" id="mag"> [필수] 개인정보 수집·이용 동의 (수집 항목: 이름, 이메일, 연락처, 문의 내용)</label>
      <p class="sf-err" id="mf-msg" role="status"></p>
      <button class="btn btn-navy" type="submit" style="width:100%">무료 상담 신청하기 <span class="arrow">→</span></button>
    </form>
    <script>
    document.getElementById('mf').addEventListener('submit',e=>{e.preventDefault();const m=document.getElementById('mf-msg'),f=['n','e','p'].map(i=>document.getElementById(i)),x=f.find(i=>!i.value.trim()||!i.checkValidity());
      if(x){m.textContent='이름, 이메일, 연락처를 모두 정확히 적어주세요.';x.focus();return}
      if(!document.getElementById('mag').checked){m.textContent='개인정보 수집·이용 동의가 필요합니다.';return}
      m.textContent='시안입니다. 실제 사이트에서는 여기서 접수되고 담당 컨설턴트가 연락드립니다.'});
    </script>"""
    contact_t = contact_t[:_fi] + _new_form + '\n' + _hide(_old_form, 'FULL FORM 메인 긴 신청서') + contact_t[_fj:]
    contact_t = contact_t.replace('<span>자세한 상담 신청서</span>','<span>상담 신청서</span>',1)
# v5.6 (2026-12-21 Tony) 메인 Contact를 Contact 페이지 첫 화면과 비슷하게: 머그잔 사진 + 두 줄 제목 + 큰 이메일 + 회사 한 줄, 그 아래 간단 신청서
_mc_hero = page_hero('contact_','분위기: 마주 앉아 머그잔을 든 두 사람','Contact','연락처만 남겨주세요.<br>저희가 먼저 연락드리겠습니다.','').replace('<section class="hero-bg">','<section class="hero-bg c-hero2 m-chero" id="contact">',1).replace('    \n  </div>\n</section>','    <a class="c-mail" href="mailto:'+EMAIL+'">'+EMAIL+'</a>\n    <p class="c-co">CLSide Inc. · Seoul, Korea</p>\n  </div>\n</section>',1)
assert 'c-mail' in _mc_hero
_ci = contact_t.index('    <div>\n      <span class="label">Contact</span>'); _cj = contact_t.index('    <form id="mf"')
_old_left = contact_t[_ci:_cj]
contact_t = contact_t[:_ci] + """    <aside>
      <h2 class="h2" style="font-size:clamp(26px,2.6vw,34px)">상담 신청</h2>
      <p class="lead" style="margin-top:16px">이름과 연락처만 남겨주셔도 담당 컨설턴트가 먼저 연락드립니다. 관심 분야와 문의 내용은 적어주시면 더 빠르게 준비해 연락드립니다.</p>
      <div class="c-side">
        <div><b>전화</b><span class="empty">대표번호</span></div>
        <div><b>상담 시간</b><span class="empty">평일 00:00–00:00</span></div>
      </div>
    </aside>
<!-- 예전 메인 Contact 왼쪽 (v5.6에서 바꿈)
""" + _old_left.replace('--','&#45;&#45;') + "-->\n" + contact_t[_cj:]
contact_t = contact_t.replace('<section class="contact" id="contact" style="padding-top:40px">','<section class="contact m-cform" id="form">',1)
assert 'm-cform' in contact_t
contact_t = contact_t.replace('<!-- CONTACT -->','<!-- CONTACT -->\n'+_mc_hero,1)
# v5.9 (2026-12-21 Tony "메인에서 상담신청 빼줘"): 메인 Contact 사진 아래 간단 신청서는 지우지 말고 주석으로 숨김. 되살리려면 SHOW_MAIN_FORM = True
SHOW_MAIN_FORM = False
if not SHOW_MAIN_FORM:
    _fi = contact_t.index('<section class="contact m-cform" id="form">'); _fj = contact_t.rindex('</section>') + len('</section>')
    contact_t = contact_t[:_fi] + '<!-- MAIN FORM 메인 상담 신청서 (숨김: 2026-12-21 Tony 요청, build.py의 SHOW_MAIN_FORM = True로 되살림)\n' + contact_t[_fi:_fj].replace('--','&#45;&#45;') + '\n-->' + contact_t[_fj:]
diag_script = old_index[old_index.index('<script>\nconst Q='):old_index.index('</script>', old_index.index('const Q='))+10].replace("'consult.html?i='","'contact.html?i='").replace("'세무·노무','경영 전략','AI 도입'","'세무·노무','승계·상속','보험·퇴직금','경영 전략','AI 도입'")+'\n'
# 2026-12-21 Tony: Self Check(자가 진단)도 지우지 말고 주석으로 숨김. 되살리려면 SHOW_DIAG = True
SHOW_DIAG = False
if not SHOW_DIAG:
    diag = '<!-- DIAGNOSIS (숨김: 2026-12-21 Tony 요청, build.py의 SHOW_DIAG = True로 되살림)\n' + diag.replace('<!-- DIAGNOSIS -->','').replace('--','&#45;&#45;').strip() + '\n-->\n\n'
    diag_script = ''
hero_main = '''<section class="hero-bg">
  <picture class="bgpic" data-season data-prefix="">
    <source media="(max-width:767px)">
    <source media="(max-width:1199px) and (orientation:portrait)">
    <img alt="">
  </picture>
  <div class="shade"></div>
  <span class="bg-hint"></span>
  <div class="wrap hero-in">
    <div class="season" id="seasonGreeting"></div>
    <div class="hero-grid">
      <h1>성장의 모든 순간,<br>가장 가까운 <em>파트너</em></h1>
      <div class="hero-side">
        <p class="hero-lead" style="margin-top:0">자금 조달, 기업 인증, 정부 지원사업, 재무·세무·노무, 가업승계·상속, 보험·퇴직금 설계, 경영 전략, 그리고 AI 전환까지. 기업이 성장하는 길 위에 항상 함께하겠습니다.</p>
        <div class="ctas" style="display:flex;gap:10px;margin-top:28px;flex-wrap:wrap">
          <a class="btn btn-gold" href="contact.html#form">무료 상담 신청 <span class="arrow">→</span></a>
{diag_btn}        </div>
      </div>
    </div>
  </div>
</section>

'''
page('index.html','씨엘사이드 CLSide | 대표의 곁, 기업 성장 파트너','자금 조달, 기업 인증, 정부 지원사업, 재무·세무·노무, 가업승계·상속, 보험·퇴직금 설계, 경영 전략부터 AI 전환(AX)까지. 대표의 곁에서 기업의 내일을 설계하는 씨엘사이드입니다.',
     hero_main.replace('{diag_btn}', '          <a class="btn btn-line" href="#diag">30초 자가 진단</a>\n' if SHOW_DIAG else '          <!-- <a class="btn btn-line" href="#diag">30초 자가 진단</a> (Self Check 숨김) -->\n')+statement+services_sec+ax+cases+diag+proc+about_t+contact_t,'index.html', script=diag_script)

# ---------- services.html ----------
blocks=''
for i,(k,t,one,items,who,case) in enumerate(SERVICES):
    lis=''.join(f'<li>{x}</li>' for x in items)
    cm=f'<div class="case-mini"><span>관련 사례</span>{case}</div>' if case else ''
    new=' <span class="new">NEW</span>' if k=='ax' else ''
    blocks+=f'''    <article class="sd" id="{k}">
      <div class="no">0{i+1}</div>
      <div><h2>{t}{new}</h2><p class="one">{one}</p><div class="for"><b>이런 기업에 맞습니다</b>{who}</div><a class="btn btn-navy go" href="contact.html#form">{t} 상담 신청 <span class="arrow">→</span></a></div>
      <div><ul>{lis}</ul>{cm}</div>
    </article>
'''
jump=''.join(f'<a href="#{k}">{t}</a>' for k,t,*_ in SERVICES)
svc_body = page_hero('service_','분위기: 네이비 톤 회의·서류 검토 장면','Service · 서비스','기업 성장에 필요한<br>8가지 전문 분야',
    '세무법인·노무법인·특허법률사무소·법무사가 한 팀으로 움직입니다.').replace('</div>\n</section>',f'<div class="svc-jump">{jump}</div>\n  </div>\n</section>',1) + f'''<section style="padding-top:100px">
  <div class="wrap">
{blocks}  </div>
</section>
'''
page('services.html','Service | 씨엘사이드 CLSide','자금 조달, 기업 인증, 정부 지원사업, 재무·세무·노무, 가업승계·상속, 보험·퇴직금 설계, 경영 전략, AI 전환. 씨엘사이드의 8가지 서비스.',svc_body,'services.html')

# ---------- process.html ----------
STEPS=[('상담 신청','당일','상담 신청서, 전화 중 편한 방법으로 기업 상황을 알려주세요. 업종, 업력, 필요한 것만 알려주셔도 됩니다.','담당 컨설턴트 배정'),
       ('무료 진단','1~3일','재무제표, 업력, 업종, 대출·보증 현황을 보고 받을 수 있는 지원과 예상 규모를 정리합니다.','진단 결과 요약 (가능한 지원, 예상 규모)'),
       ('전략 수립','1주 내외','무엇부터 신청할지 순서를 정하고, 준비 서류와 일정을 담은 로드맵을 만듭니다.','맞춤 로드맵 (순서, 서류, 일정)'),
       ('실행 · 사후관리','과제별 상이','신청서와 사업계획서 작성, 심사 대응까지 함께합니다. 승인 후에도 다음 단계 성장을 이어서 준비합니다.','자금 실행, 인증 취득, 다음 단계 제안')]
pd=''.join(f'''    <article class="pd rv"><div class="no">0{i+1}</div><div><h2>{t}</h2><span class="time">{tm}</span></div><div><p>{d}</p><div class="get"><b>받으시는 것</b>{g}</div></div></article>
''' for i,(t,tm,d,g) in enumerate(STEPS))
faq='''<section style="padding-top:40px">
  <div class="wrap faq-grid">
    <div><span class="label">FAQ</span><h2 class="h2" style="margin-top:18px">자주 묻는 질문</h2><p class="lead" style="margin-top:16px">답변은 초안입니다. 확정 후 바꿉니다.</p></div>
    <div class="faq">
      <details open><summary>상담 비용이 있나요?</summary><p>첫 상담과 진단은 무료입니다. 진행 여부를 정한 뒤 범위와 비용을 안내해 드립니다. <span class="empty">비용 구조 확인 필요</span></p></details>
      <details><summary>업력이 짧거나 신용이 낮아도 가능한가요?</summary><p>창업 기업용 보증, 소상공인 저신용 자금처럼 조건별 지원이 따로 있습니다. 진단에서 가능한 길을 먼저 확인해 드립니다.</p></details>
      <details><summary>한 번 떨어진 적이 있는데 다시 신청할 수 있나요?</summary><p>가능합니다. 떨어진 이유를 분석해 보완한 뒤 다시 승인받은 사례가 있습니다.</p></details>
      <details><summary>서울이 아닌 지역도 진행하나요?</summary><p>지자체 자금과 지역 지원사업도 함께 다룹니다.</p></details>
      <details><summary>진행 기간은 얼마나 걸리나요?</summary><p>지원사업과 기관마다 다릅니다. 진단 단계에서 예상 일정을 함께 안내해 드립니다.</p></details>
    </div>
  </div>
</section>
'''
proc_body = page_hero('process_','분위기: 계단·길처럼 단계와 방향이 느껴지는 흑백 사진','Process · 절차','상담부터 실행까지,<br>네 단계로 함께합니다','처음이어도 괜찮습니다. 무엇을 준비하면 되는지부터 알려드립니다.') + f'''<section style="padding-top:100px">
  <div class="wrap">
{pd}  </div>
</section>
''' + faq
page('process.html','Process | 씨엘사이드 CLSide','상담 신청부터 무료 진단, 전략 수립, 실행과 사후관리까지 씨엘사이드의 진행 절차.',proc_body,'process.html')

# ---------- about.html ----------
a_css = old_about[old_about.index('<style>')+7:old_about.index('</style>')]
a_css = re.sub(r'\.a-hero[^}]*\}','',a_css)
a_main = old_about[old_about.index('<main>')+6:old_about.index('</main>')].replace('재무·세무·노무, 경영 전략, 그리고 AI 전환까지','재무·세무·노무, 가업승계·상속, 보험·퇴직금 설계, 경영 전략, 그리고 AI 전환까지')
a_main = re.sub(r'<section class="a-hero.*?</section>', page_hero('about_','분위기: 높은 곳에서 본 도시 풍경, 흑백','C-Level Support &amp; Partnership','성장의 결정 앞에서<br>대표는 혼자가 아닙니다'), a_main, count=1, flags=re.S)
# 2026-12-21 Tony: 비전·미션 위에 소타이틀, Core Values 제목의 CLSide는 로고 글꼴
a_main = a_main.replace('<section style="padding-bottom:80px">\n  <div class="wrap">\n','<section style="padding-bottom:80px">\n  <div class="wrap">\n    <span class="label gold" style="display:block;margin-bottom:28px">Vision &amp; Mission</span>\n',1)
a_main = a_main.replace('씨엘사이드가 일하는 방식','<span class="wm">CLSide</span>가 일하는 방식',1)
# 2026-12-21 Tony: Brand Story도 왼쪽 정렬 (글이 왼쪽에서 시작, 심볼 그림은 오른쪽)
_m = re.search(r'    <div class="brand-mark rv">.*?</div>\n', a_main)
assert _m, 'brand-mark not found'
_bm_src = _m.group(0)
a_main = a_main.replace(_bm_src,'',1)
_i = a_main.index('<div class="wrap brand-grid">'); _j = a_main.index('</section>', _i)
_blk = a_main[_i:_j]; _k = _blk.rindex('</div>')
a_main = a_main[:_i] + _blk[:_k] + _bm_src + _blk[_k:] + a_main[_j:]
a_css = a_css.replace('.brand-grid{display:grid;grid-template-columns:1fr 1.2fr;','.brand-grid{display:grid;grid-template-columns:1.2fr 1fr;')
page('about.html','About | 씨엘사이드 CLSide','대표의 곁에서 성장의 결정을 함께 책임지는 파트너, 씨엘사이드의 비전과 미션입니다.',a_main,'about.html',extra_css=a_css)

# ---------- contact.html ----------
c_css = old_consult[old_consult.index('<style>')+7:old_consult.index('</style>')]
c_css = re.sub(r'\.c-hero[^}]*\}','',c_css)
c_css = c_css.replace('.c-grid{display:grid;grid-template-columns:.75fr 1.25fr;gap:96px;padding-top:80px;padding-bottom:140px}','.c-grid{display:grid;grid-template-columns:.75fr 1.25fr;gap:96px;padding-top:80px;padding-bottom:120px;scroll-margin-top:80px}')
form_block = cut(old_consult, '<div class="wrap c-grid">', '</main>')
form_block = form_block.replace('<div class="wrap c-grid">','<div class="wrap c-grid" id="form">',1).rstrip()
if form_block.endswith('</div>'):
    pass
form_block = form_block.replace('href="index.html">홈으로 →','href="index.html">메인으로 →')
form_block = form_block.replace('<small>가지급금·승계·고용지원금</small></span></label>','<small>가지급금·법인전환·고용지원금</small></span></label>\n          <label><input type="checkbox" name="svc"><span>가업승계·상속<small>승계 계획·상속세·증여세</small></span></label>\n          <label><input type="checkbox" name="svc"><span>보험·퇴직금 설계<small>법인보험·대표 퇴직금·퇴직연금</small></span></label>')
assert '가업승계·상속<small>' in form_block
c_script = old_consult[old_consult.index('<script>\nlet p=0'):old_consult.index('</script>', old_consult.index('let p=0'))+10]
c_script = c_script.replace("scrollTo({top:document.querySelector('.c-grid').offsetTop-100,behavior:'smooth'})","document.getElementById('form').scrollIntoView({behavior:'smooth'})")+'\n'
if not SHOW_FULL_FORM:
    SIMPLE_FORM = """<div class="wrap c-grid" id="form">
    <aside>
      <h2 class="h2" style="font-size:clamp(26px,2.6vw,34px)">상담 신청</h2>
      <p class="lead" style="margin-top:16px">이름과 연락처만 남겨주셔도 담당 컨설턴트가 먼저 연락드립니다. 관심 분야와 문의 내용은 적어주시면 더 빠르게 준비해 연락드립니다.</p>
      <div class="c-side">
        <div><b>전화</b><span class="empty">대표번호</span></div>
        <div><b>SNS 채널</b>""" + social_links('sns sns-light').replace('class="sns sns-light-i"','class="sns-i"') + """</div>
      </div>
    </aside>

    <form id="cf" novalidate>
      <input class="hp" tabindex="-1" autocomplete="off" aria-hidden="true" name="website">
      <div class="pane on" data-p="0">
        <div class="f"><label for="sf-n">이름 <i>*</i></label><input id="sf-n" required autocomplete="name"></div>
        <div class="f"><label for="sf-e">이메일 <i>*</i></label><input id="sf-e" type="email" required autocomplete="email" placeholder="name@company.com"></div>
        <div class="f"><label for="sf-p">연락처 <i>*</i></label><input id="sf-p" type="tel" required autocomplete="tel" placeholder="010-0000-0000"></div>
""" + _svc_fields("c-").replace("      <div","        <div") + """        <label class="agree"><input type="checkbox" id="ag"> [필수] 개인정보 수집·이용 동의 (수집 항목: 이름, 이메일, 연락처, 문의 내용 / 보유 기간: <span class="empty">기간</span>)</label>
        <p class="sf-err" id="sf-err" role="alert"></p>
        <button class="btn btn-gold" type="submit" style="width:100%">상담 신청하기 <span class="arrow">→</span></button>
      </div>
      <div class="pane done-box" data-p="1">
        <span class="no">접수번호 CL-<span id="no"></span></span>
        <h2 style="margin-top:14px">상담 신청이 접수되었습니다</h2>
        <p class="sub" style="margin-bottom:0">남겨주신 연락처로 담당 컨설턴트가 <span class="empty">영업일 기준 0일 이내</span> 먼저 연락드립니다.</p>
        <div class="nav-btns"><a class="link-u" href="index.html">메인으로 →</a><span></span></div>
      </div>
    </form>
  </div>"""
    form_block = SIMPLE_FORM + '\n' + _hide(form_block, 'FULL FORM 3단계 상담 신청서')
    c_script = """<script>
// 간단 상담 신청서: 이름·이메일·연락처 + 개인정보 동의 (시안: 실제 전송 없음)
document.getElementById('cf').addEventListener('submit',e=>{e.preventDefault();
  const err=document.getElementById('sf-err'),need=['sf-n','sf-e','sf-p'].map(id=>document.getElementById(id));
  const miss=need.find(x=>!x.value.trim()||!x.checkValidity());
  if(miss){err.textContent='이름, 이메일, 연락처를 모두 정확히 적어주세요.';miss.focus();return}
  if(!document.getElementById('ag').checked){err.textContent='개인정보 수집·이용 동의가 필요합니다.';return}
  err.textContent='';
  document.getElementById('no').textContent=new Date().toISOString().slice(2,10).replace(/-/g,'')+'-'+String(Math.floor(Math.random()*900+100));
  document.querySelectorAll('#cf .pane').forEach((x,i)=>x.classList.toggle('on',i===1));
  document.getElementById('form').scrollIntoView({behavior:'smooth'})});
</script>
"""
contact_body = page_hero('contact_','분위기: 마주 앉아 머그잔을 든 두 사람','Contact','연락처만 남겨주세요.<br>저희가 먼저 연락드리겠습니다.','').replace('<section class="hero-bg">','<section class="hero-bg c-hero2">',1).replace('    \n  </div>\n</section>','''    <a class="c-mail" href="mailto:'''+EMAIL+'''">'''+EMAIL+'''</a>
    <p class="c-co">CLSide Inc. · Seoul, Korea</p>
  </div>
</section>''',1) + '''
''' + form_block + '''
<section id="map" style="padding-top:40px;scroll-margin-top:80px">
  <div class="wrap">
    <span class="label">Location · 오시는 길</span>
    <h2 class="h2" style="margin-top:18px">찾아오시는 길</h2>
    <div class="map">지도 자리 (네이버·카카오 지도 임베드 또는 링크)</div>
    <div class="loc">
      <div><b>주소</b><span class="empty">주소</span></div>
      <div><b>대중교통</b><span class="empty">가까운 역 · 출구</span></div>
      <div><b>주차</b><span class="empty">주차 안내</span></div>
      <div><b>상담 시간</b><span class="empty">평일 00:00–00:00</span></div>
      <div><b>전화</b><span class="empty">대표번호</span></div>
      <div><b>이메일</b><span class="empty">이메일</span></div>
    </div>
  </div>
</section>
'''
# 2026-12-21 Tony: 찾아오시는 길은 지우지 말고 주석으로 숨김. 되살리려면 SHOW_MAP = True
SHOW_MAP = False
if not SHOW_MAP:
    _i = contact_body.index('<section id="map"'); _j = contact_body.index('</section>', _i) + len('</section>')
    contact_body = contact_body[:_i] + '<!-- MAP (숨김: 2026-12-21 Tony 요청, build.py의 SHOW_MAP = True로 되살림)\n' + contact_body[_i:_j].replace('--','&#45;&#45;') + '\n-->' + contact_body[_j:]
page('contact.html','Contact | 씨엘사이드 CLSide','씨엘사이드 상담 신청, 연락처'+(', 오시는 길.' if SHOW_MAP else '.'),contact_body,'contact.html',extra_css=c_css,script=c_script)

# ---------- consult.html → contact.html#form ----------
(OUT/'consult.html').write_text('<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url=contact.html#form"><title>상담 신청 | CLSide</title></head><body><a href="contact.html#form">상담 신청 페이지로 이동</a></body></html>\n')
print('built')
