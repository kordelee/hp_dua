# CLSide 홈페이지

(주)씨엘사이드 CLSide Inc. 홈페이지 — 지금 주소 https://kordelee.github.io/hp_dua/ (도메인 www.clside.com은 나중에 연결)

GitHub Pages로 저장소 루트를 그대로 공개한다.

## 폴더 구조

```
index.html  services.html  process.html  about.html  contact.html   페이지
consult.html            예전 주소 → contact.html#form 으로 이동만
css/style.css           스타일
js/common.js            스크립트 (헤더, 메뉴, 숫자 카운트업, 아코디언 등)
assets/
  favicon/              파비콘, 앱 아이콘
  icons/                아이콘 (SNS 등, 필요할 때)
  images/               배경·섹션 사진 (이름_가로_세로.webp)
  logo/                 로고 심볼 (symbol.svg), 로고 보드 원본
  ogimg/                SNS 공유 이미지 (1200×630)
  originals/            사진 원본 (Unsplash)
docs/prd.md             요구사항 (PRD)
_dev/                   공개 안 됨: build/(build.py와 원본 조각), ref/(비교 페이지), archive/(예전 버전)
robots.txt  sitemap.xml  CLAUDE.md  README.md
(CNAME은 도메인을 연결할 때 추가)
```

## 수정 방법

페이지와 css/js는 `_dev/build/build.py`가 만든다. build.py를 고친 뒤 저장소 루트에서

```
python _dev/build/build.py   (Windows는 python, 맥·리눅스는 python3)
```
