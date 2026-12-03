# 허스텔러 캐러셀

허스텔러 제품명이나 사진을 넣으면 인스타그램 캐러셀(표지 A/B + 본문)과 영상 프롬프트를 만들어 주는 자동화입니다.
아비브 캐러셀 자동화와 같은 구조에 허스텔러 톤(크림 배경 · 딥 그린 · 아치형 사진 · 세리프 워드마크)을 입혔습니다.

## 사용법
1. Claude Code에서 새 세션을 시작합니다 (폴더는 상관없음).
2. 메시지 창에 입력합니다:
   ```
   /hersteller-carousel 원더 베지 젤 크림
   ```
3. 결과는 `output\<제품명>\`에 저장됩니다.
   - `01_cover_A.png`, `01_cover_B.png`: 제목만 다른 표지 2장
   - `02_page.png` ~: 공통 본문
   - `video_prompts.md`: Google Flow 등에 붙여 넣을 영상 프롬프트 3종 + A/B 훅
   - `carousel.json`: 문구 원본 (고쳐서 다시 렌더링 가능)
   - `sources.md`: 확인한 상품 정보와 문구 근거

예시 결과: `output\원더 베지 하이드레이팅 젤 크림\` (2026.11.30 실제 실행)

## 브라우저 도구 (허스텔러_캐러셀_도구.html)
- 더블클릭해서 열면 브라우저에서 바로 동작해요 (설치 없음).
- 젤 크림 · 카밍 데이즈 앰플 · 컬러 립밤 · 퍼퓸 핸드 밤 4종이 미리 들어 있어요.
- **Claude Code 결과 불러오기**: `output\<제품명>\` 폴더를 고르면 카드가 그려지고, 문구·디자인을 고쳐 PNG로 저장할 수 있어요.

## 직접 고쳐서 다시 만들기
```
powershell -ExecutionPolicy Bypass -File render.ps1 -Data "output\<제품명>\carousel.json"
```

## 초기화
`/hersteller-carousel 초기화 <제품명>` 또는 `reset.ps1 -Product "<제품명>"` (지우지 않고 `output\_보관\`으로 옮김)

## 구성
- `C:\Users\Admin\.claude\skills\hersteller-carousel\SKILL.md`: 정보 수집·문구·프롬프트 규칙
- `template\card.html`: 카드 디자인 틀 (1080×1350)
- `render.ps1` / `preview.ps1`: Edge로 카드·후보 이미지를 PNG로 저장
- `products\`: 올리브영 대표 이미지에서 인증 배지를 잘라 낸 제품 사진 4장 (원본은 `products\_원본`)

제품 정보 출처: 올리브영 상품정보 제공고시 (2026.11.30 확인). 모든 결과물은 지원·연습용 시안이며 실제 허스텔러 광고가 아닙니다.
