# 그림 규칙 (ChatGPT 이미지 만들기용)

카드뉴스 안에 넣는 **그림**(사용 순서, 주의사항 같은 장면)은 이 규칙으로 만듭니다.
2026-12-17 피노 헤어팩 7·8장에서 사용자가 고른 그림체예요.

## 원칙

- **카드 분위기에 맞추기**: 크림·피치·코랄·브라운 색만 씁니다 (`templates/recipe_html/style.css`와 같은 색).
- **실사 ✗, 이모지 ✗**: 사진처럼 보이면 안 되고, 굵은 선 아이콘처럼 보여도 안 됩니다. 부드러운 과슈(물감) 일러스트로 만듭니다.
- **얼굴은 그림체로**: 2026-12-28 사용자가 "앞모습으로, 얼굴 보여도 된다"고 정했어요. 눈을 감은 앞모습 얼굴까지는 괜찮아요(닥터지 세럼 6번). 다만 실제 사람 사진처럼 보이는 실사는 쓰지 않아요.
- **글자·숫자·로고 금지**: 그림 안에 글자를 넣지 않습니다 (카드 글과 겹침). 실제 브랜드 로고도 그리지 않습니다.
- **출처 표기**: 그 카드의 출처 줄에 `그림 · AI 생성(ChatGPT)`라고 적고, 캡션과 `올리기_안내.md`에도 적습니다.
- 그림 속 제품 통은 실제 제품이 아닌 **비슷한 느낌의 연출**이라고 안내 파일에 적습니다.

## 붙여 넣을 문장 (영어가 결과가 더 안정적이에요)

⚠️ ChatGPT 입력창에서는 **줄바꿈 없이 한 줄로** 보냅니다. 줄을 바꾸면 Enter로 중간에 전송돼요.

### 공통 스타일 (모든 그림 앞에 붙이기)

```
Style: soft hand-painted editorial illustration, gouache / pastel texture, gentle shading, NOT photorealistic and NOT flat emoji or icon style, no thick black outlines. Color palette only: cream #FFF8EF background, peach #F8D3C0, light peach #FBE6DA, terracotta coral #C9735A, warm brown #3B2A24. Calm, clean beauty-magazine mood. Absolutely no text, no letters, no numbers, no logos. No faces visible (back view or cropped below the chin).
```

### 사용 순서 3단계 (한 장에 3칸 → 잘라서 씀)

```
One landscape 3:2 image split into 3 equal tall panels side by side, separated by thin cream gaps. Panel 1: (1단계 장면). Panel 2: (2단계 장면). Panel 3: (3단계 장면).
```

- 한 장에 3칸으로 만들면 세 그림의 그림체가 똑같이 나와요.
- 잘라서 `assets/products/날짜_제품_gpt_step1w.jpg`처럼 저장하고, cards.json의 steps 카드에 `"thumb_wh": [250, 180]`, `"big_thumbs": true`를 적으면 그림이 크게 들어가요.

### 넓은 그림 한 장 (text 카드 아래)

```
Now make one more single image in exactly the same painted style and palette as the previous image. Landscape 2:1 wide. Scene: (장면 설명), plenty of soft cream space around the scene.
```

- cards.json의 text 카드에 `"card_photo": "그림 경로"`, `"photo_h": 440`을 적으면 카드 너비로 들어가요.

## 장면 예시 (피노 헤어팩 때 쓴 것)

| 칸 | 장면 |
|---|---|
| 1단계 | a young woman seen from behind, long wet dark brown hair wrapped in a soft white towel, both hands gently pressing the towel (not rubbing), a few small water drops |
| 2단계 | close-up of hands applying a pearly, glossy, jelly-textured hair mask to the ends of long dark brown hair; a small round jar with a red lid (no label) beside it |
| 3단계 | a handheld shower head rinsing long dark brown hair with soft streams of water, shiny clean hair, light bubbles washing away |
| 넓은 그림 | a woman leaning over a bathroom sink seen from the side and slightly behind (face hidden by hair), thoroughly rinsing the hair mask out of her long dark brown hair with a handheld shower head |
