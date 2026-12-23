# 스킬 모음

Claude Code에서 `/스킬이름`으로 불러 쓰는 작업 설명서(SKILL.md) 19개를 모아 둔 곳이에요.
원본은 이 컴퓨터의 `C:\Users\Admin\.claude\skills\`(어디서나 쓰는 스킬)와 각 프로젝트의 `.claude\skills\`(그 폴더에서만 쓰는 스킬)에 있고, 매일 밤 자동 업로드 때 이 폴더로 복사돼요.
여기서 고쳐도 원본에는 반영되지 않으니, 고칠 때는 원본을 고쳐 주세요.

| 스킬 | 하는 일 | 작업 폴더 |
|---|---|---|
| **콘텐츠 제작 · 캐러셀** | | |
| [abib-carousel](abib-carousel/SKILL.md) | 아비브 제품명·사진으로 인스타그램 캐러셀(표지 A/B + 본문)과 영상 프롬프트 만들기 | [carousels/아비브 캐러셀](../carousels/아비브%20캐러셀) |
| [hersteller-carousel](hersteller-carousel/SKILL.md) | 허스텔러 제품으로 같은 방식의 캐러셀 만들기 | [carousels/허스텔러 캐러셀](../carousels/허스텔러%20캐러셀) |
| [lensme-carousel](lensme-carousel/SKILL.md) | 렌즈미 제품으로 같은 방식의 캐러셀 만들기 | 아직 작업 폴더 없음 |
| **영상 · 글** | | |
| [motion-reel](motion-reel/SKILL.md) | 찍은 영상 없이 글자·사진이 움직이는 세로 영상(릴스, mp4) 만들기 | 어디서나 |
| [content-writer](content-writer/SKILL.md) | 주제나 제품명 → 자료 조사 → 후킹 3개 → 릴스 대본·카드뉴스 구성 → 출처·사실 확인표 | 어디서나 |
| [voice-dna](voice-dna/SKILL.md) | 내 계정(@weekly.beauty.recipe) 말투로 캡션·대본·카드 문구 쓰기·고치기 | 어디서나 |
| **기획 · 리서치 · 시딩** | | |
| [persona-cjm](persona-cjm/SKILL.md) | 브랜드·상품·타깃·상황만 바꿔 5-Whys 페르소나와 6단계 고객여정지도(CJM), 숏폼·팝업·투어 기획서 만들기 | 바탕 화면\11.12 (GitHub에는 스킬만) |
| [persona-analysis](persona-analysis/SKILL.md) | 카드뉴스 타깃(20~30대 뷰티 초보) 페르소나 정리·문구 점검 | 이 저장소(cardnews-bot) |
| [seeding-sheet](seeding-sheet/SKILL.md) | 크리에이터 시딩 관리 시트(.xlsx): 드롭다운·상태별 색상·저장·공유율 자동 계산, 연락 문구 6단계 | 어디서나 |
| **리뷰 · 광고 · 검수** | | |
| [review-persona](review-persona/SKILL.md) | 쇼핑몰 리뷰로 고객 유형을 나누고 유형별 비율·불만 순위 정리, 불만마다 10개씩 직접 읽어 확인 | 어디서나 |
| [competitor-ads](competitor-ads/SKILL.md) | 공개 광고 라이브러리에서 경쟁 브랜드 광고를 모아 메시지·후킹·CTA로 나누고 쓸 패턴 5가지 정리 | 어디서나 |
| [blancnature-ads](blancnature-ads/SKILL.md) | 블랑네이처 광고를 비슷한 브랜드와 비교해, 리뷰에는 있는데 광고가 아직 안 하는 말 찾기 | 어디서나 |
| [first-3sec](first-3sec/SKILL.md) | 리뷰에서 고객 유형별로 망설이는 이유를 찾아 숏폼 첫 3초 문구 A/B안 쓰기, 위험한 문구 거르기 | 어디서나 |
| [ai-check](ai-check/SKILL.md) | AI로 만든 이미지·영상·카드뉴스를 공식 자료와 맞춰 제품 글자·용기·숫자·AI 생성 표시 검수 | 어디서나 |
| [reel-report](reel-report/SKILL.md) | 릴스 조회수·3초 재생률·저장·공유로 A/B안 비교, 다음에 바꿀 것 하나 정하기 | 어디서나 |
| **BM · 상품 기획** | | |
| [idea-finder](idea-finder/SKILL.md) | 리뷰에서 손님이 이미 하는 행동(섞어 쓰기·다시 사기)을 세어 신제품·리필 후보로 잇기, 신호마다 10개씩 직접 확인 | 어디서나 |
| [review-watch](review-watch/SKILL.md) | 출시 뒤 새 리뷰를 모아 정해 둔 불만 비율이 목표(예: 3%)를 넘는지 감시, 불만은 사람이 읽고 확정 | 어디서나 |
| [channel-check](channel-check/SKILL.md) | 공식몰·무신사·올리브영 품절·판매가·평점·리뷰 수를 한 표로 모으고 지난번과 달라진 것 알리기 | 어디서나 |
| **AI 팀장** | | |
| [ai-team](ai-team/SKILL.md) | 하고 싶은 일을 말하면 조사·광고 분석·대본·말투·영상·캐러셀 스킬 중 필요한 것을 골라 순서대로 진행 | 어디서나 |

## 다른 컴퓨터에서 쓰려면

1. 쓰고 싶은 스킬 폴더(예: `abib-carousel`)를 그 컴퓨터의 `C:\Users\<사용자>\.claude\skills\` 안에 복사해요.
2. SKILL.md 안의 작업 폴더 경로(`C:\Users\Admin\OneDrive\바탕 화면\...`)를 그 컴퓨터에 맞게 바꿔요.
