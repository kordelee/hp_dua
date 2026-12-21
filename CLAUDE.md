# CLAUDE.md
- 요구사항은 docs/prd.md
- 페이지(HTML)·css/style.css·js/common.js는 `_dev/build/build.py`로 만든다. 고칠 때는 build.py를 고치고 `python3 _dev/build/build.py`로 다시 만든다. (생성된 파일을 직접 고치면 다음 빌드 때 덮어써진다.)
- `_dev/`(빌드 스크립트·비교 페이지·예전 버전)는 밑줄로 시작해서 GitHub Pages에 올라가지 않는다.
- 사이트 문구는 한국어, 회사명은 "CLSide"로 통일. "주석 처리"는 지우지 말고 HTML 주석으로 숨김 (build.py의 SHOW_ 값).
