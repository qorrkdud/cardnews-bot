# 아비브 캐러셀

아비브 제품명을 입력하면 인스타그램 캐러셀(표지 A/B + 본문 3장)과 영상 프롬프트를 만들어 주는 자동화입니다.

## 사용법
1. Claude Code에서 **새 세션**을 시작합니다 (폴더는 상관없음).
2. 메시지 창에 입력합니다:
   ```
   /abib-carousel 어성초 에센스 패드
   ```
3. 결과는 `output\<제품명>\`에 저장됩니다.
   - `01_cover_A.png`, `01_cover_B.png`: 제목만 다른 표지 2장
   - `02_page.png` ~ `04_page.png`: 공통 본문
   - `video_prompts.md`: 다른 사이트(Google Flow 등)에 붙여 넣을 영상 프롬프트 3종 + A/B 훅
   - `carousel.json`: 문구 원본 (고쳐서 다시 렌더링 가능)
   - `sources.md`: 참고한 제품 페이지

## 브라우저 도구 (아비브_캐러셀_도구.html)
- 더블클릭해서 열면 브라우저에서 바로 동작해요 (설치 없음).
- **새로 만들기**: 제품을 고르거나 이미지만 넣어도 캐러셀 A/B + 영상 프롬프트를 만들어요.
- **Claude Code 결과 불러오기**: `output\<제품명>\`의 `carousel.json` + 제품 이미지 (+ `video_prompts.md`)를 고르면 카드가 그려지고, 문구·디자인을 고쳐 PNG로 저장할 수 있어요.
- **초기화** 버튼으로 처음 상태로 돌아가요.

## 초기화 (Claude Code)
```
/abib-carousel 초기화 어성초 에센스 패드
```
결과를 지우지 않고 `output\_보관\`으로 옮겨요. 직접 하려면 `reset.ps1 -Product "<제품명>"` (전체는 `-All`).

## 직접 고쳐서 다시 만들기
`carousel.json`의 문구를 고친 뒤:
```
powershell -ExecutionPolicy Bypass -File render.ps1 -Data "output\<제품명>\carousel.json"
```

## 제품 이미지를 직접 넣고 싶을 때
`output\<제품명>\product.png`(글자 없는 제품 이미지)를 먼저 넣어 두면 그 이미지를 씁니다.

## 구성
- `C:\Users\Admin\.claude\skills\abib-carousel\SKILL.md`: 정보 수집·문구·프롬프트 규칙 (사용자 전체 스킬이라 어느 폴더의 세션에서나 `/abib-carousel` 사용 가능)
- `template/card.html`: 카드 디자인 틀 (1080×1350)
- `render.ps1`: Edge로 카드를 PNG로 저장

모든 결과물은 지원·연습용 시안이며 실제 아비브 광고가 아닙니다.

