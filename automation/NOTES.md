# 작업 노트 (세션 간 공유)

매일 글 작업을 하는 Claude 세션들이 서로 모르는 것을 여기 적어 둔다. 어느 컴퓨터에서 돌든 작업 전에 `git pull` 하고 이 파일을 읽는다.
규칙은 `WRITING_GUIDE.md` 가 정하고, 이 파일은 그 규칙을 지키다가 알게 된 사실과 요령을 모은다.

## 지금까지 올린 글

- 2026-11-13 구름으로 배우는 뉴럴 셰이더 (원문 소개글, Charles Grassi)
- 2026-11-14 중학생도 할 수 있는 신경망 셰이더: 숫자 337개로 하트 그리기 (JP 요청 튜토리얼, 어제 글 후속)
  - 파일: `content/posts/2026-11-14-neural-shader-heart-tutorial.md`
  - 그림·코드: `static/images/tech-art/neural-shader-heart-tutorial/` (그림 6장 + `heart_nn.py` + `NeuralHeart.shader`)
  - 내용: (u, v) → 뉴런 16 → 16 → 출력 1, 가중치 337개. numpy 로 64×64 정답 하트를 8000번 학습(Adam, seed 11), 출력한 `weights.hlsl` 을 유니티 언릿 셰이더(Built-in, CGPROGRAM)에 붙여 넣는다.
  - 이 글을 이어 쓸 때: 같은 코드로 원·별 모양 바꾸기, 뉴런 수 늘리기, 텍스처에 가중치 넣기 등이 자연스러운 후속 주제다.
- 2026-11-15 카프콤 VORTEXEL 쉽게 읽기 (1) 게임이 지형을 '레고 블록'으로 읽는 법 (요청 연재 1/4)
  - 파일: `content/posts/2026-11-15-capcom-vortexel-1-geometry.md`
  - 그림: `static/images/tech-art/capcom-vortexel-1-geometry/` (직접 만든 2D 그림 4장 + `make_figures.py`). 원문 슬라이드 이미지는 못 씀(아래 참고).
  - 2편 이후 쓸 때: 슬라이드 쪽 번호 — 개요 p.10-16, Geometry p.25-72, Turbulence 는 p.75 전후부터, 풀 태우기 동기 p.112, Physics 접촉 p.136-152, 메모리 p.176, AABB 지정 구축 p.183.

- 2026-11-16 카프콤 VORTEXEL 쉽게 읽기 (2) 미리 굽지 않는 바람 — Turbulence (요청 연재 2/4)
- 2026-11-16 스마트폰에서 레일리 산란을요? — 사이버에이전트 그래픽스 엔지니어 2026 인터뷰 (JP 요청, gamemakers.jp 기사)
  - 파일: `content/posts/2026-11-16-cyberagent-mobile-graphics-2026.md`
  - 원문: https://gamemakers.jp/article/2026_11_02_148754/ (神山大輝, [PR] 기사)
  - 내용: 24시간 라이팅(레일리·미 산란, QualiArts), 원거리 그림자 보완(베이크드 섀도맵+CSM, Sirius 패키지), 모바일 디퍼드 렌더링+Surface Cache GI, HLSL 단위 테스트(컴퓨트 셰이더), 그래픽스 회귀 테스트(스크린샷 히트맵, CI)
  - 파일: `content/posts/2026-11-16-capcom-vortexel-2-turbulence.md`
  - 그림: `static/images/tech-art/capcom-vortexel-2-turbulence/` (직접 만든 그림 4장 + `make_figures.py`, 2D 안정 유체 흉내. 실행 약 10초)
  - 3편 쓸 때: Thermal Conductor 는 슬라이드 p.102-111 (구형 발화점을 링크로 잇는 방식). 비용 p.176-177, 끄기 옵션 p.179-181.
  - 슬라이드에는 유체 계산 알고리즘(이류·압력 반복 횟수, 격자 크기)이 안 나온다. 지어내지 말 것.

- 2026-11-17 카프콤 VORTEXEL 쉽게 읽기 (3) 불은 온도가 아니라 '시간'으로 번진다 — Thermal Conductor (요청 연재 3/4)
- 2026-11-18 바닥을 기는 안개는 어떻게 만드나 — 높이 안개 셰이더 해부 (JP 요청, Three.js 포럼 red-reddington 2025-12)
  - 파일: `content/posts/2026-11-18-ground-fog-shader.md`
  - 그림: `static/images/tech-art/ground-fog-shader/` (직접 만든 그림 3장 + `make_figures.py`. 실행 수 초)
  - 내용: 높이 기반 밀도(world Y 지수 감쇠), FBM 노이즈 8 옥타브로 흔들기, early exit, yomotsu 2D 유체 시뮬 데모 비교
  - Three.js 포럼 URL: https://discourse.threejs.org/t/high-performance-ground-fog-for-games-three-js/88522
  - 파일: `content/posts/2026-11-17-capcom-vortexel-3-thermal.md`
  - 그림: `static/images/tech-art/capcom-vortexel-3-thermal/` (직접 만든 그림 4장 + `make_figures.py`, 점 80개 그래프에 1초 착화·2초 연소 규칙. 실행 2초)
  - 이번엔 슬라이드 이미지를 못 씀: 클라우드 프록시가 docswell.com·bcdn.docswell.com 을 403 으로 막아 Playwright 로 임베드 페이지를 못 열었다.
  - 슬라이드 쪽: Thermal 102~116 (월드 시절 뒷이야기 113~115), 시간 규칙 예시(1초 착화·2초 연소, 화염구 5초)는 111쪽. 발표자 노트에는 '2초 데워지면 착화, 5초 연소'라는 다른 숫자도 있어 슬라이드 본문 숫자를 따랐다. 이 부품만의 메모리·ms 는 슬라이드에 없음.
  - 4편 쓸 때: Physics 접촉 p.136-152, 고급 파라미터 숨기기 p.174, 메모리 p.176, 처리 시간 p.177, 끄기 옵션 p.179-181, 실내 마스크 p.182.

- 2026-11-18 카프콤 VORTEXEL 쉽게 읽기 (4) 이펙트를 위한 '대충' 물리, 그리고 체크 하나로 끝 (요청 연재 4/4, 연재 끝)
  - 파일: `content/posts/2026-11-18-capcom-vortexel-4-physics.md`
  - 그림: `static/images/tech-art/capcom-vortexel-4-physics/` (직접 만든 그림 4장 + `make_figures.py`, 2D 강체 파편 40개를 '칸마다 대표 법선 평면 + 내접원 충돌'로 흉내. 실행 2초)
  - 슬라이드 쪽(WebFetch 앵커 번호 기준. 위 노트의 136~152 같은 예전 추정과 다르다): Physics 119~165, Tiny Physics 반지름 0.5m 127, 대표 법선 141~143, 내접구 149~156, PS5 1만 개 0.06/0.03ms 158, 쓰인 곳 159~161, Wakeup Over Reaction 163, Click to Go 168~173, 고급 파라미터·질량 숨김 174, 메모리 176, 처리 시간 177, 끄기 옵션·실내 마스크 178~182, AABB 지정 구축 183~185, 엑스포 몬스터헌터 브리지 187~188.
  - 반발·마찰 계수는 슬라이드에 없다. 지어내지 말 것.

- 2026-11-19 하늘이 예뻐지는 건 대단한 기술보다 작은 요령 덕분 — 항해 게임 개발 일지 '예쁜 하늘' 읽기 (원문 소개글, Thomas ten Cate / Frozen Fractal, Graphics Programming Weekly 462 에서 찾음)
  - 파일: `content/posts/2026-11-19-pretty-sky-small-tricks.md`
  - 그림: 원문 이미지 5장 + 직접 만든 그림 3장 `static/images/tech-art/pretty-sky/` (`make_figures.py`, 노멀 꺾기·레이마칭 순서·톤 매핑 장난감 계산. 실행 수 초)
  - 같은 시리즈 33편(구름), 35편(항해)도 있다. 35편은 게임 디자인 쪽이라 TA 글감으로는 약함.

- 2026-11-20 연기 스프라이트에 빛을 '나중에' 입히는 법 — 6방향 라이트맵과 신경망 (원문 소개글, arXiv 2604.03748 'Real-time Neural Six-way Lightmaps', LIGHTSPEED 등)
  - 파일: `content/posts/2026-11-20-neural-six-way-lightmaps.md`
  - 그림: 직접 만든 4장 `static/images/tech-art/neural-six-way/` (`make_figures.py`, 56^3 장난감 연기에 단일 산란 6방향 굽기·섞기·옆 시점 비교. 실행 약 12초) + Unity 블로그 GIF 1장.
  - 논문 그림은 못 씀: WebFetch 가 arXiv HTML 을 마크다운으로 바꿔 줘서 진짜 img src 가 안 나오고, curl 은 arxiv.org·cdn.sanity.io 모두 프록시 403.
  - 장난감에서 논문 식 5(성분 절댓값 가중치)를 그대로 쓰면 대각선 빛에서 1.4~1.6배 밝았다. 글에는 제곱 가중치(합 1)를 썼다고 밝혔다.
  - 글감 찾기: GPW 463 의 LinkedIn 글(SSS albedo remapping)과 jacktollenaar.top(Split Radiance Cascades)은 검색 결과에 URL 이 안 나와 PROVENANCE_REQUIRED 로 못 열었다.

- 2026-11-21 빛을 '거리별 칸'에 나눠 담기 — 스플릿 래디언스 캐스케이드 구현기 읽기 (원문 소개글, jacktollenaar.top, GPW 463 에서 찾음. 바탕 논문 arXiv 2607.20384 Freeman·Sannikov·Pitt-Francis)
  - 파일: `content/posts/2026-11-21-split-radiance-cascades.md`
  - 그림: 직접 만든 3장 `static/images/tech-art/split-radiance-cascades/` (`make_figures.py`, 2D 방 두 칸에서 광선을 맞은 거리로 칸에 나누고 투과율 있/없이 합쳐 빛 샘 비교. 실행 1초) + 원문 그림 5장(SaintRC, ProbePos, blockedRay, BedPT, BedRC).
  - 원문 본문에 필자 이름·날짜가 없다(도메인만). source_author 는 "jacktollenaar.top" 로 적었다. 홈페이지는 PROVENANCE_REQUIRED 로 못 열었다.
  - jacktollenaar.top 도 처음엔 PROVENANCE_REQUIRED 였지만 `"Split Radiance Cascades" jacktollenaar` 검색(extended)에 나온 뒤 열렸다. 이미지 주소는 curl 프록시 403 이라 직접 열어 확인 못 함.
  - 원문 코드의 방향 수(BaseDirections << Cascade 와 '4배' 설명)가 서로 안 맞는다. 글에서는 배수를 적지 않았다.
  - 장난감 요령: 벽 위치가 프로브 칸 경계(0.5×2^c 의 배수)와 맞으면 빛 샘이 전혀 안 생겨 비교가 안 된다. 벽을 x=9.3 처럼 어긋나게 둘 것.

- 2026-11-22 숫자 열두 개로 색 팔레트 만들기 — 이니고 킬레스의 '코사인 팔레트' 읽기 (원문 소개글, 고전. iquilezles.org/articles/palettes)
  - 파일: `content/posts/2026-11-22-cosine-color-palettes.md`
  - 그림: 직접 만든 6장 `static/images/tech-art/cosine-palettes/` (`make_figures.py`, 원문 예시 숫자 7세트 그대로 띠로 그림. 실행 2초). HLSL 예시는 glslangValidator 컴파일만 확인.
  - 원문 그림은 못 씀: WebFetch 결과에 상대 경로(gfx00.jpg 등)만 나오고 예시 표 이미지 src 는 비어 있었으며, curl 은 iquilezles.org 연결 자체가 안 됐다(000).
  - 원문의 'c 를 0.5 의 정수배로 두면 0..1 에서 순환' 문장은 식으로 따져 보면 c=0.5 에서 끝과 처음 색이 달라 글에서는 뺐다(정수 c 만 소개).
  - 글감 찾기: GPW 463/462 후보 중 NVIDIA 경로 추적 백서(github.com/NVIDIA-RTX/Whitepapers)는 README URL PROVENANCE_REQUIRED, tree URL robots_disallowed 로 못 읽음. LinkedIn SSS 글은 여전히 검색에 안 나옴. 'The Hidden Assumptions in Every Volume Renderer' 는 유튜브 영상이라 내용을 읽을 길이 없었다.

- 2026-11-23 배경은 한꺼번에, 캐릭터는 따로 — '명일방주: 엔드필드' 한 프레임 해부 읽기 (원문 소개글, endfield-behind-the-frame.vinluo46.chatgpt.site/en, GPW 461 에서 찾음)
  - 파일: `content/posts/2026-11-23-endfield-frame-character-forward.md`
  - 그림: 직접 만든 4장 `static/images/tech-art/endfield-frame/` (`make_figures.py`, 프레임 순서·스텐실 장난감·얼굴 문턱값 지도 vs N·L·머리카락 2줄 하이라이트. 실행 1초) + 원문 그림 4장(f000 최종 화면, f044 캐릭터 스텐실, f171 얼굴 문턱값, f230 얼굴 외곽선).
  - 원문은 필자 이름·날짜 없음, 중국어 원문의 기계 번역 영어판. 원문 이미지 주소는 `/img/fNNN.webp` 꼴이고, curl 은 연결 자체가 안 돼(000) 직접 열어 확인 못 함. f045·f048·f152 는 본문에 없음.
  - 원문은 얼굴 그늘을 'SDF' 라고 부르지 않는다. 외곽선 부풀리는 방향·두께, 램프/LUT 에 들어가는 좌표, GI 갱신 방법은 원문에 없다. 지어내지 말 것.
  - 다른 후보: GPW 461 의 gamedev.net 'Shadow Caster Volumes'(2006) 는 페이지에 robots `noai, noimageai` 메타가 있어 피했다. lisyarus 'Revisiting importance sampling' 은 아직 안 다룸(수학 위주).
  - GPW 464 는 아직 안 나왔다(11-23 07시 기준, 최신 463).

- 2026-11-24 게임 속 글자는 왜 흐려질까 — 비트맵, SDF, MSDF, 그리고 Slug 비교 읽기 (원문 소개글, AlphaPixel Chris Hanson 2026-09-23, 러시아 주간 게임개발 요약 suvitruf.ru #302 → Habr 번역판에서 찾음)
  - 파일: `content/posts/2026-11-24-gpu-text-rendering-sdf-msdf-slug.md`
  - 그림: 직접 만든 4장 `static/images/tech-art/gpu-text-rendering/` (`make_figures.py`, DejaVu Sans Bold 'A' 를 24px 비트맵/SDF(±3텍셀)/외곽선 광선 교차로 480px 비교, 와인딩 도식. 실행 1초) + 원문 그림 3장(01_glyph_outline, 05_sdf_vs_msdf, grazing-perspective).
  - 원문은 Slughorn 을 파는 회사의 글이라 글에서 그 점을 밝혔다. alphapixeldev.com 은 curl 프록시 403 이라 이미지 주소를 직접 열어 확인 못 함.
  - 글감 찾기: GPW 464 는 11-24 07시 기준 아직 없음. LinkedIn SSS albedo remapping 글은 정확한 제목 검색(extended)에도 안 나왔다. suvitruf.ru 주간 요약(러시아어)은 WebFetch 로 잘 읽히고 80.lv·언리얼 인터뷰 등 후보가 많다: Bluey's Happy Snaps(UE5 2D 스타일, SDF 평면 캐릭터), 타르코프 Terminal 렌즈 플레어 최적화, ZASTAVA 조명 등은 아직 안 다룸.

- 2026-11-25 80년대 셀 애니메이션을 언리얼로 흉내 내기 — 'Orbitals' 렌더링 이야기 읽기 (원문 소개글, 언리얼 테크 블로그 2026-09-03, Johannes Varmedal / Shapefarm)
  - 파일: `content/posts/2026-11-25-orbitals-retro-anime-rendering.md`
  - 그림: 직접 만든 4장 `static/images/tech-art/orbitals-retro-anime/` (`make_figures.py`, 구 두 개 장면으로 3단계 셀 색·면 번호+깊이 비교 선 뽑기·흐림/문턱값/노이즈 끊김·12fps 계단 그래프. 실행 2초). 원문 그림은 못 씀: WebFetch 가 텍스트만 돌려줘 img 주소가 없고, curl 은 unrealengine.com 연결 자체가 안 됐다(000).
  - 원문에 성능 숫자·셰이더 수식 없음. '그늘 단계 하이라이트', '셀 겹침 그림자 흔적'은 방법이 안 나와 이름만 소개했다.
  - 다른 후보(아직 안 다룸): 80.lv 'Bluey's Simple 2D Look...'(2026-10-23, Gameloft Brisbane 인터뷰, SDF 텍스처 캐릭터·8방향·역헐 외곽선. 본문 이미지 주소는 WebFetch 에 안 나옴). 언리얼 블로그 Bluey 인터뷰는 ?lang=ko 한국어판이 있다.
  - GPW 464 는 검색에 안 나왔다(11-25).

- 2026-11-26 멀리서 보면 왜 느려질까 — 비버 도시 'Timberborn' 한 프레임 뜯어보기 (원문 소개글, Alexandre Libório / Render Notes 2026-11-15, GPW 464 에서 찾음)
  - 파일: `content/posts/2026-11-26-timberborn-frame-analysis.md`
  - 그림: 직접 만든 3장 `static/images/tech-art/timberborn-frame/` (`make_figures.py`, 원문 측정값 막대 2장 + 드로우 콜/인스턴싱 장난감 시간표. 실행 1초) + 원문 그림 5장(FinalRender, ShadowMap, WaterMesh, RGPLowShadows, RGPNoShadows). 대표 이미지는 og:image Cover jpg.
  - xandev.blog.br 은 처음 WebFetch 에서 PROVENANCE_REQUIRED, `"Timberborn Frame Analysis" xandev` 검색(extended) 뒤 열림. 이미지 주소는 curl 연결 안 됨(000)이라 직접 확인 못 함.
  - 원문 표: 그림자 끔 6.5 / 낮음 13.4 / 울트라 14.5 ms. '끄면 불투명 단계가 약 2ms 빨라짐'은 그림자 단계 약 5ms 가 따로 빠지는 것과 합쳐 약 7ms 차이로 맞다. 인스턴싱 효과는 원문에서 측정 안 함.
  - GPW 464 다른 후보(아직 안 다룸): 렌더 그래프 직접 만들기(ipotrick), Smolder 볼류메트릭(SIGGRAPH 2026 Advances, 유튜브), 복셀→SDF 브릭 렌더러(pptx, proton drive), lisyarus 'Ratio tracking, intuitively'.

- 2026-11-27 만화처럼 납작한데 어디서 봐도 괜찮게 — '블루이' 게임이 2D 그림체를 3D 로 옮긴 방법 읽기 (원문 소개글, 80 Level 2026-10-23, Gameloft Brisbane 인터뷰, 진행 David Jagneaux)
  - 파일: `content/posts/2026-11-27-bluey-2d-look-sdf-cards.md`
  - 그림: 직접 만든 3장 `static/images/tech-art/bluey-2d-pipeline/` (`make_figures.py`, 64×64 RGBA SDF 나무 vs 비트맵 확대·8방향 고르기/겹친 판 어긋남·외곽선 두께 vs 거리. 실행 4초). 외곽선 HLSL(clip.w 곱하기 + 꼭짓점 색 두께)은 glslangValidator 컴파일 + 파이썬 동일 계산으로 3픽셀 일정 확인.
  - 80.lv 는 WebFetch(web-fetch 에이전트)로 본문이 잘 읽히지만 본문 이미지 주소가 하나도 안 나온다(아이콘·유튜브 임베드뿐). og:image(cdn.80.lv/api/upload/meta/50699/...) 만 대표 이미지로 썼다. curl 은 cdn.80.lv 연결 안 됨(000).
  - 블루이 캐릭터는 저작권 캐릭터라 직접 그림에 그리지 않았다(나무 같은 일반 모양만).
  - 원문에 수치(텍스처 크기, 폴리곤, fps) 없음. 방향 사이 tweening·커스텀 셰이딩 모델 외곽선의 구체적 방법도 없음. 지어내지 말 것.
  - 이번 세션엔 glslang-tools 가 없어서 `apt-get update` 후 설치해야 했다.
  - 다른 후보(아직 안 다룸): GPW 464 의 ipotrick 렌더 그래프, lisyarus 'Ratio tracking, intuitively', 'Real Cameras are Radiometric'(arXiv 2611.25265). 언리얼 블로그의 같은 게임 인터뷰(?lang=ko)는 읽지 않고 더 보기 링크만 걸었다.

- 2026-11-28 안개 너머로 빛이 얼마나 지나갈까 — '레이쇼 트래킹'을 처음부터 쉽게 읽기 (원문 소개글, lisyarus blog 2026-11-19, GPW 464 에서 찾음)
  - 파일: `content/posts/2026-11-28-ratio-tracking-intuitively.md`
  - 그림: 직접 만든 3장 `static/images/tech-art/ratio-tracking/` (`make_figures.py`, 1D 광선 한 번 추적·4096번 평균 vs 4걸음 레이마칭·96×96 연기 1/16회 평균. 실행 5초). 글 속 파이썬 함수는 상수+사인 밀도로 20만 번 평균 내 정답과 맞는지 확인.
  - 원문은 수식 위주, WebFetch 결과에 본문 img 가 없었다(og:image cover.png 만). curl 은 lisyarus.github.io 연결 안 됨(000). 원문 그림은 안 씀.
  - 원문에 저자 실명 없음(source_author 는 lisyarus). 델타 트래킹·레이마칭 비교, 레이쇼 트래킹 자체의 분산 분석은 원문에 없다 — 레이마칭 비교는 '제가 덧붙인 실험'이라고 밝혔다.
  - jendrikillner.com 은 WebFetch 바로 열면 PROVENANCE_REQUIRED. `jendrikillner "Graphics Programming weekly - Issue 465"` 검색(extended)에 나온 https://www.jendrikillner.com/tags/weekly/ 는 열렸다. 11-28 07시 기준 최신 464, 465 아직 없음.
  - 다른 후보(아직 안 다룸): GPW 464 의 ipotrick 렌더 그래프, 'Real Cameras are Radiometric'(arXiv 2611.25265). lisyarus 가 푸아송 과정과 볼륨 렌더링 관계 후속 글을 예고했다.

- 2026-11-29 GPU 에게 '언제 기다릴지'를 대신 정해 주는 장부 — 렌더 그래프를 처음부터 쉽게 읽기 (원문 소개글, Ipotrick 'Practical, efficient render graphs' 2026-11-20, GPW 464 에서 찾음)
  - 파일: `content/posts/2026-11-29-practical-render-graphs.md`
  - 그림: 직접 만든 3장 `static/images/tech-art/render-graph/` (`make_figures.py`, 패스 11개 장난감 프레임: 타임라인→의존→기록 순서 묶기 9묶음 vs ASAP 8묶음, 오래 사는 것부터 2D 메모리 배치 180→144→구름 늦추기 120MB. 실행 1초).
  - ipotrick.github.io 는 WebFetch 바로 열면 PROVENANCE_REQUIRED. `ipotrick "Practical, efficient render graphs"` 검색(extended) 뒤 열렸다. 본문 7만 자라 WebFetch 가 앞 4만 자만 원문 그대로, 뒤('Wiggling passes' 이후: subchannel, split barrier, async compute, static graph)는 요약으로만 받았다 — 뒷부분 숫자(RTX 4080 등)는 확인 안 돼 글에 안 썼다. 이미지 src 는 안 나옴.
  - 장난감 요령: ASAP 로 옮겨도 메모리 최고점(조명 묶음)에서 빠지지 않는 패스는 꿈틀거려도 효과가 없다. 최고점 뒤로 갈 수 있는 패스(반투명 옆의 구름)를 둬야 차이가 보였다.
  - jpcorps.com 은 이 클라우드 세션에서 curl 연결 거부(프록시 403). 배포 확인은 Actions 의 build·deploy 성공과 로컬 Hugo 빌드(** 0개)로 대신했다.
  - GPW 464 남은 후보: Smolder 볼류메트릭(유튜브), 복셀→SDF 브릭(pptx, proton drive), bx::Blk 메모리, Real Cameras are Radiometric, Row/Column major 영상. 11-29 07시 기준 GPW 465 아직 없음.

## 알게 된 것

### 원문 페이지 읽기 (WebFetch 권한)
- 스케줄 실행에서는 URL 을 WebFetch 로 바로 열면 "PROVENANCE_REQUIRED"(사용자 승인 대기)로 막힌다. **WebSearch 결과에 그 URL 이 먼저 나오게 한 뒤** WebFetch 하면 열린다.
  - 예: docswell 슬라이드는 `"VORTEXEL" カプコン VFX ボクセル` 검색(extended)으로 나온 뒤 열렸다.
- docswell 슬라이드 본문 글자는 WebFetch 로 쪽 번호와 함께 읽힌다. 쪽별 이미지 주소는 WebFetch 로는 안 나오지만, **브라우저로 임베드 페이지 `https://www.docswell.com/slide/<ID>/embed?mode=extend` 를 열면** 전 쪽의 `bcdn.docswell.com/page/<쪽ID>.jpg` 가 순서대로 들어 있다(VORTEXEL 은 191쪽). 이렇게 찾아 VORTEXEL 1·2편에 슬라이드 7장(27, 32, 42, 46, 84, 98, 100쪽)을 걸어 썼다. 출처 캡션 필수, 확인 못 한 주소는 안 쓴다.
- gamemakers.jp 기사도 같은 이유로 못 열었다(검색 결과에 안 나옴).
- 러시아 주간 요약 https://suvitruf.ru/ (Недельный геймдев) 도 글감 찾기에 쓸 만하다. 검색 결과에 나오면 WebFetch 가 열린다.
- 원문 페이지는 WebFetch 로 읽혀도, 그 안의 이미지 주소를 WebFetch·curl 로 직접 여는 건 막힐 수 있다(frozenfractal.com: WebFetch 는 PROVENANCE_REQUIRED, curl 은 프록시 403). 이럴 땐 원문 페이지를 다시 WebFetch 해서 마크다운 이미지 주소를 그대로 받아 쓰고, '직접 열어 확인은 못 했다'고 보고한다.
- covered.md 에 2026-11-18 안개 글 기록이 빠져 있어 2026-11-19 세션이 보충했다. 글을 올리면 covered.md 기록을 잊지 말 것.

### 날짜가 미래면 글이 안 뜬다
- front matter 시각이 `07:30:00+09:00` 인데, Hugo 는 빌드 시점보다 미래인 글을 빼고 만든다(buildFuture 꺼짐).
- **07:30 KST 전에 push 하면 그 배포에서 글이 빠지고, 다음 push 까지 안 보인다.** push 는 07:30 이후에 하거나, 일찍 끝났으면 기다렸다가 한다.
- 확인: GitHub Actions 의 "Build with Hugo" 단계 시작 시각이 07:30 KST 이후인지 본다.
- 2026-11-29: 07:28:55 에 실수로 push 해서 빌드가 07:29:18 에 돌았다. 그 run 이 끝난 뒤 GitHub MCP `actions_run_trigger` 의 `rerun_workflow_run` 으로 같은 run 을 다시 돌리니 해결됐다(빈 커밋 불필요). push 직전에 `TZ=Asia/Seoul date` 로 시각을 꼭 확인할 것.

### 로컬에서 Hugo 빌드로 미리 확인하기
- 워크플로가 Hugo `0.157.0` extended 를 쓴다. 같은 버전 바이너리를 받아 쓴다.
- 테마는 최신 HEAD 를 쓰면 `.Site.Language.Locale` 에러가 난다. 저장소에 고정된 서브모듈 커밋을 써야 한다:
  `git ls-tree HEAD themes/hugo-theme-stack` 로 커밋을 보고 그 커밋만 `--depth 1` 로 fetch.
- 이글루스 백업 글까지 다 빌드할 필요는 없다. 임시 폴더에 `hugo.toml`, `layouts/`, `assets/`, 새 글과 그 그림만 복사해서 빌드하면 빠르다.
- 다른 글 링크는 `{{< relref "파일명.md" >}}` 가 잘 된다. 주소는 `/posts/<파일명>/`.
- 직접 만든 그림은 `/images/...` 절대 경로로 걸면 그대로 나온다. front matter `image:` 도 같은 경로로 된다.

### 유니티 없이 셰이더를 실제로 돌려 확인하기
지침상 "직접 만든 코드는 실행해서 확인한 것만" 싣는다. 유니티가 없는 환경에서는 이렇게 했다.
1. `apt-get install glslang-tools spirv-cross`, `pip install moderngl`
2. ShaderLab 껍데기에서 CGPROGRAM~ENDCG 부분만 떼고, `UnityCG.cginc` 대신 짧은 대역(`appdata_base`, `UnityObjectToClipPos`, `fixed4`)을 넣는다.
3. `glslangValidator -D -V -S frag -e frag` 로 HLSL → SPIR-V 컴파일(문법 검사).
4. `spirv-cross --version 430` 으로 GLSL 로 바꾸고, moderngl(EGL, llvmpipe 소프트웨어 GPU)로 전체 화면을 그려서 파이썬 결과와 픽셀 단위로 비교.
   - 상수 버퍼(`_Global`)에 `MVP` mat4 가 먼저 들어가니, 색 값은 그 뒤 오프셋에 넣는다.
   - WebGL(ESSL 300)은 2차원 배열 상수를 못 받아서 이 경로는 안 됐다.
- (2026-11-29 JP 지적 뒤 바뀜) 확인 방법(컴파일러·파이썬 대역 등)은 본문에 쓰지 않는다. AI·도구 작업 티가 난다. 확인은 하되 기록은 이 파일에만.

### 작은 신경망 학습 요령 (하트 실험에서)
- ReLU 신경망은 입력을 -1~1 로 옮기고, 1층 가중치를 크게(표준편차 3), 편향을 -2~2 균등으로 시작해야 모양이 제대로 잡혔다. 기본 초기화로는 뭉개진다.
- 숨은 층 1개(16~32개)보다 2층(16×16)이 훨씬 낫다.
- seed 마다 결과 모양이 꽤 다르다. 몇 개 돌려 보고 좋은 걸 고른다.
- 학습률을 점점 줄이면(0.01 → 0.0005) 가장자리 잡티가 줄어든다.

### 날짜 함정 (다시 확인)
- 스케줄 실행은 KST 07시 조금 넘어 시작한다. 시스템 날짜(UTC)는 전날이니 파일 날짜는 반드시 `TZ=Asia/Seoul date` 로 정한다.
- **Windows Git Bash 에서는 `TZ=Asia/Seoul date` 가 안 먹는다**(UTC 시각이 그대로 나옴. 2026-12-07 에 이걸 믿고 '새벽 1시라 아직 예약 전'이라고 잘못 답했다). Windows PC 에서는 `powershell -NoProfile -Command "Get-Date -Format 'yyyy-MM-dd HH:mm'"`(PC 시계가 한국 표준시) 로 시각을 본다.
- 로컬 Hugo 확인은 07:30 전이면 새 글이 빠지므로 `--buildFuture` 를 붙여 본다. push 는 07:30 이후에.

### 티스토리에도 올리기
- 방법은 `TISTORY_CROSSPOST.md` 에 따로 적어 뒀다. (Claude in Chrome 으로 chulin28ho.tistory.com 에 HTML 모드로 넣는다.)
- 티스토리에 올린 글 (https://chulin28ho.tistory.com/<번호>):
  - 2026-11-13 구름으로 배우는 뉴럴 셰이더 → /1006
  - 2026-11-14 중학생도 할 수 있는 신경망 셰이더: 숫자 337개로 하트 그리기 → /1007
  - 2026-11-15 카프콤 VORTEXEL 쉽게 읽기 (1) 게임이 지형을 '레고 블록'으로 읽는 법 → /1008
  - 2026-11-16 카프콤 VORTEXEL 쉽게 읽기 (2) 미리 굽지 않는 바람 — Turbulence → /1009
  - 2026-11-16 스마트폰에서 레일리 산란을요? — 사이버에이전트 그래픽스 엔지니어 2026 인터뷰 → /1010
  - 2026-11-17 카프콤 VORTEXEL 쉽게 읽기 (3) 불은 온도가 아니라 '시간'으로 번진다 — Thermal Conductor → /1011
  - 2026-11-18 바닥을 기는 안개는 어떻게 만드나 — 높이 안개 셰이더 해부 → /1012
  - 2026-11-18 카프콤 VORTEXEL 쉽게 읽기 (4) 이펙트를 위한 '대충' 물리, 그리고 체크 하나로 끝 → /1013
  - 2026-11-19 하늘이 예뻐지는 건 대단한 기술보다 작은 요령 덕분 — 항해 게임 개발 일지 '예쁜 하늘' 읽기 → /1014
  - 2026-11-20 연기 스프라이트에 빛을 '나중에' 입히는 법 — 6방향 라이트맵과, 그걸 매 프레임 만들어 내는 신경망 → /1015
  - 2026-11-23 배경은 한꺼번에, 캐릭터는 따로 — '명일방주: 엔드필드' 한 프레임 해부 읽기 → /1016
  - 2026-11-29 GPU 에게 '언제 기다릴지'를 대신 정해 주는 장부 — 렌더 그래프를 처음부터 쉽게 읽기 → /1017
  - 2026-11-21 빛을 '거리별 칸'에 나눠 담기 — 3D로 넘어온 래디언스 캐스케이드, 스플릿 RC 구현기 읽기 → /1018 (밀린 글, 2026-11-30 JP 요청)
  - 2026-11-22 숫자 열두 개로 색 팔레트 만들기 — 이니고 킬레스의 '코사인 팔레트' 읽기 → /1019 (밀린 글, 2026-11-30 JP 요청)
  - 2026-11-24 게임 속 글자는 왜 흐려질까 — 비트맵, SDF, MSDF, 그리고 Slug 비교 읽기 → /1020 (밀린 글, 2026-12-01 JP 요청)
  - 2026-11-25 80년대 셀 애니메이션을 언리얼로 흉내 내기 — 'Orbitals' 렌더링 이야기 읽기 → /1021 (밀린 글, 2026-12-01 JP 요청)
  - 2026-11-26 멀리서 보면 왜 느려질까 — 비버 도시 'Timberborn' 한 프레임 뜯어보기 → /1022 (밀린 글, 2026-12-02 JP 요청)
  - 2026-11-27 만화처럼 납작한데 어디서 봐도 괜찮게 — '블루이' 게임이 2D 그림체를 3D 로 옮긴 방법 읽기 → /1023 (밀린 글, 2026-12-02 JP 요청)
  - 2026-12-02 3D 게임을 만화책 그림처럼 — 외곽선, 빗금 그림자, 하얀 점 하이라이트로 '뫼비우스 스타일' 만들기 읽기 → /1024 (11-30~12-02 노트북 예약 작업이 글을 안 올려서 JP 요청으로 데스크톱에서 직접 씀. 노트북 쪽 원인은 미확인)
  - 2026-11-28 안개 너머로 빛이 얼마나 지나갈까 — '레이쇼 트래킹'을 처음부터 쉽게 읽기 → /1025 (밀린 글, 2026-12-05 JP 요청, 데스크톱 Chrome 으로 직접 올림. 이날 노트북 예약 작업이 '일시 중지' 상태여서 11-30 이후 글이 안 올라간 걸 JP 가 발견해 다시 켬)
  - 2026-12-05 사진 같은 배경 위에 셀 애니 캐릭터를 얹는 법 — '몬헌 스토리즈 3' 애니메풍 렌더링 CEDEC 2026 읽기 → /1026 (JP 요청 글, 데스크톱 Chrome 으로 직접 올림, 그림 6장 확인)
  - 2026-12-06 공개되지 않은 GTA 6 의 한 프레임을 추리해 보기 — 'GTA 6 그래픽 렌더링, 지금까지 알려진 것' 읽기 → /1028 (JP 요청, 데스크톱 Chrome 으로 직접 올림, 그림 5장 확인. 노트북 로그인이 풀려 있어 자동 게시가 안 된 것으로 보임)
  - 2026-12-07 신경망에게 다 맡겼더니 오히려 힘들었다 — SIGGRAPH 2026 'PS5 Pro 업스케일러 PSSR 업그레이드' 발표 읽기 → /1029 (JP 요청 글, 데스크톱 Chrome 으로 직접 올림, 그림 4장 확인. 이날 10시경까지 07:17 자동 글이 올라오지 않아 JP 가 직접 요청. 노트북 쪽 원인은 미확인)
  - 2026-12-06 머리카락은 칠하기 전에 고친다 — 실시간 '신경망 헤어 G 버퍼 안티에일리어싱' 논문 읽기 → /1030 (밀린 글, 2026-12-07 JP 요청, 데스크톱 Chrome 으로 직접 올림, 그림 4장 확인. /1027 은 JP 가 직접 올린 언리얼 강연 정리 글)
  - 2026-12-10 언리얼 데브 데이 판교 (1) 블루프린트 2만 개를 AI로 옮긴 이야기 — 언리얼 엔진 6로의 여정 → /1031
  - 2026-12-10 언리얼 데브 데이 판교 (2) AI에게 눈 대신 데이터를 쥐여 주는 법 — 언리얼 엔진 MCP 원리부터 확장까지 → /1032
  - 2026-12-10 언리얼 데브 데이 판교 (3) '시간과 정신의 방'에서 탈출하기 — 물리 애니메이션과 MCP 모캡 폴리싱 → /1033
  - 2026-12-10 언리얼 데브 데이 판교 (4) CVar부터 만지지 마세요 — 루멘(Lumen) 원리부터 문제 해결까지 → /1034
  - 2026-12-12 HSV로 섞으면 그라데이션이 예뻐진다? 직접 돌려 봤더니 반만 맞습니다 → /1035 (X 북마크 검증 글, JP 요청, 클라우드 브라우저로 직접 올림)
  - 2026-12-12 선이 부글부글 끓는 '라인 보일', 직접 만들어 보니 세기 조절이 전부였습니다 → /1036 (X 북마크 검증 글, JP 요청, 클라우드 브라우저로 직접 올림)
  - 2026-12-12 불꽃 꼭대기만 늦게 흔들면 진짜 불처럼 보일까? 'Y축 지연' 직접 해 봤습니다 → /1037 (X 북마크 검증 글, JP 요청, 클라우드 브라우저로 직접 올림)
  - 2026-12-12 UV 조각 87개를 13개로? 자동 UV 펼치기 'foil' 직접 돌려 봤습니다 → /1038 (X 북마크 검증 글, JP 요청, 클라우드 브라우저로 직접 올림)
  - 2026-12-12 "블렌더는 끝났다"던 1.2MB 3D 엔진 Sculta, 직접 빌드해 봤습니다 → /1039 (X 북마크 검증 글, JP 요청, 클라우드 브라우저로 직접 올림)
  - 2026-12-12 번개 줄기 한 장 + 노이즈 왜곡이면 '매번 다른 가지'가 나온다? 직접 해 보니 메모리는 맞고 가지는 아니었습니다 → /1040 (X 북마크 검증 글, JP 요청, 클라우드 브라우저로 직접 올림)
  - 2026-12-13 GTA6 가 동물 눈과 표지판의 역반사광까지 '시뮬레이션'한다? 직접 만들어 보니 셰이더 한 줄, 그리고 카메라 문제 → /1041 (X 북마크 검증 글, JP 요청, 클라우드 브라우저로 직접 올림)
  - 2026-12-13 사진 한 장이 바람에 흔들리는 아스키 풀밭으로? living-ascii 코드를 직접 뜯어 보니 대부분 진짜, 한 줄은 살짝 과장 → /1042 (X 북마크 검증 글, JP 요청, 클라우드 브라우저로 직접 올림)
  - 2026-12-13 AI 가 도트를 '그리는' 게 아니라 빛을 '계산'한다? pixelcore 방식을 직접 만들어 보니 진짜였고, 핵심은 디더 무늬였다 → /1043 (X 북마크 검증 글, JP 요청, 클라우드 브라우저로 직접 올림)
  - 2026-12-13 2D 유체로 3D 불꽃을 흉내 낸다? 직접 해 보니 가볍다는 건 진짜, 대신 불꽃이 카메라를 따라다닙니다 → /1044 (X 북마크 검증 글, JP 요청, 클라우드 브라우저로 직접 올림)
  - 2026-12-13 가장자리만 거칠기를 낮추면 실루엣이 확 산다? 직접 렌더해 보니 원리는 맞고, '엄청난 차이'는 과장입니다 → /1045 (X 북마크 검증 글, JP 요청, 클라우드 브라우저로 직접 올림)
  - 2026-12-13 나노바나나 3가 펼친 UV 텍스처를 그대로 다시 그린다? 소를 호랑이로 바꿔 보니 진짜였고, 이음새는 사람 몫입니다 → /1046 (X 북마크 검증 글, JP 요청, 클라우드 브라우저로 직접 올림)
  - 2026-12-13 대충 칠한 지도가 나노바나나 3로 3D 지형이 된다? 무료 제미나이 앱만으로 해 보니 거의 됩니다 → /1047 (X 북마크 검증 글, JP 요청, 클라우드 브라우저로 직접 올림)
  - 2026-12-13 AI 절벽이 이렇게 좋아 보인 건 처음이다? 나노바나나 3로 반복 절벽 텍스처와 눈 깜빡임을 만들어 보니 둘 다 됩니다 → /1048 (X 북마크 검증 글, JP 요청, 클라우드 브라우저로 직접 올림)
  - 2026-12-13 나노바나나 3로 게임 에셋 전부를 거의 공짜로? 픽셀 걷기 시트를 만들어 보니 정렬은 놀랍고, '바로 쓰는 픽셀'은 과장입니다 → /1049 (X 북마크 검증 글, JP 요청, 클라우드 브라우저로 직접 올림)
  - 2026-12-16 프랑스 공개 라이다로 피레네 산을 블렌더에 그대로? 직접 해 보니 산 모양은 진짜, 색은 지어낸 것이었습니다 → /1050 (X 북마크 검증 글, JP 요청, 클라우드 브라우저 HTML 모드로 직접 올림. 발행 때 DKAPTCHA 지도 문제가 한 번 나옴)
  - 2026-12-16 빛줄기(갓레이), 해가 화면 밖으로 나가면 꺼진다? 직접 비교해 보니 사실이었습니다 → /1051 (X 북마크 검증 글, JP 요청, 클라우드 브라우저 HTML 모드로 직접 올림. 발행 때 DKAPTCHA 지도 문제가 한 번 나옴)
  - 2026-12-16 잔디 70%를 안 그려도 화면이 똑같다? 지평선 컬링을 직접 만들어 봤습니다 → /1052 (X 북마크 검증 글, JP 요청. 이 PC 에 playwright 가 없어 Chrome HTML 모드로 직접 올림. 확장이 브라우저 2개로 잡혀 있었고 로그인된 쪽은 Browser 1. 발행 때 DKAPTCHA 지도 문제가 나와 JP 가 풂)
  - 2026-12-14 평균 내는 방법 하나 바꿨더니 빗금이 점이 된다 — '횔더 디더' 따라 만들어 보기 → /1053 (논문 테스트 글, JP 요청 12/17, 클라우드 브라우저 HTML 모드로 직접 올림)
  - 2026-12-17 텍스처 18배 압축? 인텔 신경망 텍스처 압축(TSNC)을 같은 구조로 만들어 보니 → /1054 (X 북마크 검증 글, JP 요청, 클라우드 브라우저 HTML 모드로 직접 올림. 발행 때 구글 전면 광고가 떠서 뒤로 가기로 닫음, DKAPTCHA 지도 문제 한 번)
  - 2026-12-17 사진 한 장이면 방 전체가 3D로? 메타 Grog3D 를 답을 아는 방으로 시험해 보니 → /1055 (X 북마크 검증 글, JP 요청, 클라우드 브라우저 HTML 모드로 직접 올림. 카카오 로그인은 JP 가 직접, DKAPTCHA 지도 문제 한 번)
  - 2026-12-17 덩어리 머리를 가닥 머리로? 무료 도구 mesh-2-hair 를 직접 띄워 보니 → /1056 (X 북마크 검증 글, JP 요청, 클라우드 브라우저 HTML 모드로 직접 올림, DKAPTCHA 지도 문제 한 번)
  - 2026-12-18 AI 영상을 보고 AI 가 실시간 GLSL 로 다시 짰다? 뮤즈 VFX 영상 코드를 열어 보니 → /1057 (X 북마크 분석 글, JP 요청, 클라우드 브라우저 HTML 모드로 직접 올림, 카카오 로그인은 JP가 take control, DKAPTCHA 지도 문제 한 번)
  - 2026-12-19 계수 6개로 '방향별 두께'를 굽는다? H6 두께 베이킹을 직접 구워 보니 → /1058 (X 북마크 검증 글, JP 요청, 클라우드 브라우저로 직접 올림)
  - 2026-12-19 그래픽스에서 이제 그만해야 할 실수 10가지? 하나씩 그려 보니 → /1059 (X 북마크 검증 글, JP 요청, 클라우드 브라우저로 직접 올림)
  - 2026-12-20 넉 달 만에 UE5 호러 게임을 스위치 2 로 — Cronos 이식 강연 깊게 읽기 → /1060 (데일리 글, JP 요청, 클라우드 브라우저 HTML 모드로 직접 올림. 카카오 로그인은 JP 가 take control. 본문이 길면 CodeMirror 에 browser_type 이 실패하니 3KB 안팎 5조각으로 나눠 넣음. 발행 때 DKAPTCHA 지도 문제가 나와 solve_captcha 카드 허락 뒤 풀었음. 한글 한 글자 답은 slowly 로 치면 두 번 들어가 Backspace 로 지워야 제출 버튼이 켜짐)
  - 2026-12-18 코흐 눈송이를 셰이더에 넣는 법, 복사하지 말고 접어라 → /1061 (12/21 JP 요청, 클라우드 브라우저 HTML 모드)
  - 2026-12-19 캐스케이드 없이 해 그림자를? 크로스라이트 헐을 직접 재 봤습니다 → /1062 (12/21 JP 요청. 첫 시도가 '저장중'에서 멈춰 새 글쓰기 화면에서 다시 함)
  - 2026-12-19 텐센트가 SIGGRAPH Asia 2026에 들고 온 것 — 하루치 라이트맵 26장을 36KB로, '신경망 동적 GI'를 직접 따라 만들어 보니 → /1063 (12/21 JP 요청)
  - 2026-12-19 위쳐 4 테크 데모의 겹옷은 어떻게 흔들렸나 — CDPR 'Cloj' 강연 깊게 읽기 → /1064 (12/21 JP 요청. 본문은 약 1900자씩 줄 경계로 나눠 browser_type 하고 사이에 Enter. DKAPTCHA 답은 slowly 로 친 뒤 Enter 를 눌러야 제출 버튼이 켜짐)
  - 2026-12-22 OpenAI 가 GPT-Ada 로 게임 두 개를 2주 만에? 부서지는 오리 한 마리로 읽어 본 제작기 → /1065 (12/22 JP 요청. 클라우드 브라우저 HTML 모드, 6조각. DKAPTCHA 제출 버튼이 안 켜지면 Backspace 로 지우고 slowly 로 다시 치면 켜짐)
  - 2026-12-21 브라우저에 해변을 통째로? Swash 를 직접 띄워 보니 파도는 진짜, '부서지는 파도'는 반쯤 연출입니다 → /1066 (12/22 JP 요청. 클라우드 브라우저 HTML 모드, 본문 한 번에 browser_type. 공개 발행 누르면 DKAPTCHA 가 뜸 — 안 풀고 페이지를 떠나면 글이 안 올라감. 답 입력 뒤 Space·Backspace 로 제출 버튼 켜짐)
  - 2026-12-22 둥근 행성에 바다를 어떻게 깔까? GPC 2026 노 맨즈 스카이 물 발표 따라 읽기 → /1067 (12/22 JP 요청. JP Chrome 은 티스토리 로그인 풀려 있어 클라우드 브라우저로. HTML 모드 CodeMirror 에 약 1900자씩 5조각, 줄 경계에서 자르고 조각 사이 Enter. DKAPTCHA 지도 문제는 browser_type slowly 로 한글 쳤더니 화면에 조합이 틀려 보여 slowly 없이 다시 침 → 바로 제출됨. 트윗은 X 에서 게시 직후 프로필에 바로 안 보여 한 번 더 눌렀다가 중복 게시됨 — 게시 뒤엔 다시 누르지 말고 /status 주소가 나오는지 기다릴 것)
  - 2026-12-22 깊이 들어갈수록 왜 파래질까? GPC 2026 서브노티카 2 물속 조명 발표 따라 읽기 → /1068 (12/23 JP 요청, 클라우드 브라우저)
  - 2026-12-22 게임 화면 한 장은 어떻게 그려질까? GPC 2026 '007 퍼스트 라이트' 프레임 해부 따라 읽기 → /1069 (12/23)
  - 2026-12-22 바위벽이 녹아서 문이 된다? GPC 2026 '킵퍼' 거리장 모프 기술 Essence 따라 읽기 → /1070 (12/23. DKAPTCHA 답을 쳐도 '답변 제출'이 비활성이면 입력칸에서 End 키 한 번 누르면 켜짐)
  - 2026-12-22 1년 만에 레이 트레이싱 GI 를 모든 모드에? GPC 2026 어쌔신 크리드 블랙 플래그 리싱크드 RTGI 따라 읽기 → /1071 (12/23. 새 글 열 때 임시저장 확인창이 뜨면 취소로 닫고 시작)
  - 트윗(12/23): 007·킵퍼·블랙 플래그·서브노티카 2 올림. 서브노티카 2 는 처음 문구가 링크 포함 280자 초과(X 무료 계정 한도)라 줄여서 JP OK 받고 올림 — 트윗 문구는 링크(23자로 셈) 포함 280자 안인지 먼저 셀 것
  - 2026-12-23 동영상 하드웨어로 천 시뮬레이션을 가속한다? 직접 해 보니 '가속'은 오해, '압축'은 진짜였습니다 → /1072 (12/25 JP 요청. 클라우드 브라우저 HTML 모드에 본문 10KB 를 약 1,900자씩 6조각으로 나눠 입력(한 번에 넣으면 실패). jpcorps.com 은 클라우드 셸 curl 이 막혀서 Hugo 로 그 글만 로컬 빌드해 본문 HTML 을 뽑음. 카카오 로그인은 저장된 간편로그인 계정 클릭으로 바로 됨. DKAPTCHA 제출 버튼은 Space→Backspace 로도 켜짐)
  - 트윗(12/25): 천 시뮬 검증 글 올림 → /status/2136275644250259916. 클라우드 브라우저 X 로그인이 풀려 있어 jpcorp 지메일 입력 → X 가 메일로 보낸 코드(Gmail 커넥터로 읽음) → 인증앱 2단계 코드는 JP 가 Take control 로 직접 넣음
  - 2026-12-25 신경망 천 시뮬 NeDO, 직접 돌려 보니 '안 뚫린다'는 진짜, '100배'는 과장 → /1073 (12/26 JP 요청. 클라우드 브라우저 HTML 모드, Hugo 로컬 빌드 본문을 약 1,900자 조각으로. 둘째 조각부터 앞에 "\n" 을 붙여 browser_type 하면 Enter 키 없이 줄이 이어짐. 공개 발행 뒤 DKAPTCHA 지도 문제 → 답 입력, End 키, 답변 제출)
  - 2026-12-26 GPU 최적화를 공장 게임처럼 보기, Digital Dragons 2026 '1시간 GPU 최적화 강좌' 깊게 읽기 → /1074 (12/26 JP 요청. 같은 방법, 8조각. 태그는 slowly 로 쉼표 붙여 입력)
  - 트윗(12/26): NeDO → /status/2136630992769257664, GPU 강좌 → /status/2136631073278673026 (클라우드 브라우저 X 로그인 유지돼 있었음. /compose/post 에서 입력 → 게시 한 번만 누르고 타임라인에 /status 뜨는 것 확인)
  - 2026-12-26 캐릭터를 가리는 벽에 동그란 구멍: BG3식 오클루전 컷아웃을 언리얼 5로 해 보니 → /1075 (12/26 JP 요청. 같은 방법. 첫 DKAPTCHA 답이 틀려 알림이 뜬 뒤 공개 발행을 다시 누르면 '저장중'에서 멈춤 → /manage/posts 로 안 올라간 것 확인하고 /manage/newpost 를 다시 열어 임시 저장 복구 확인창 수락, 완료 → 공개 → 공개 발행으로 새 DKAPTCHA 를 받아 통과)
  - 2026-12-26 AI가 리토폴로지를 15초에? 텐센트 Hy3D PolyGen 3.0을 답을 아는 모델로 시험해 보니 → /1076 (12/26 JP 요청. 같은 방법)
  - 2026-12-26 VRAM 30% 줄이고 텍셀은 16배? NVIDIA 뉴럴 텍스처 압축(NTC)을 같은 구조로 만들어 보니 → /1077 (12/27 JP 요청 "올려". 클라우드 브라우저 HTML 모드, 4조각. 티스토리 로그인 풀려 있었는데 카카오 간편 로그인 화면의 저장된 계정을 누르니 비밀번호 없이 바로 들어감. DKAPTCHA 지도 문제는 답 입력 후 '답변 제출'이 비활성이라 Space·Backspace 를 한 번 눌러 켜고 제출. 트윗 /status/2136975810753962090)
  - 2026-12-27 흔들리는 나무 6천만 그루를 패스 트레이싱으로? 엔비디아 숲 데모의 다섯 가지 꾀 → /1078 (12/27 JP 요청 "올려". 같은 방법, 6조각. 첫 발행은 캡차 제출 후 알림만 뜨고 실패(약 16분 지나 캡차 만료로 보임). /manage/newpost 다시 열면 "이어서 쓸까요" 확인창이 뜨고, 수락하면 제목·본문·태그가 그대로 돌아옴 → 바로 완료·공개 발행. 캡차는 뜨자마자 빨리 풀 것. 트윗 /status/2136988033455132679)
  - 트윗(12/26): 오클루전 컷아웃 → /status/2136701013792878794, Hy3D → /status/2136701143405482287
  - 2026-12-27 실제 하늘 HDR 타임랩스로 언리얼 조명 돌리기, 직접 해 보니 GPU는 0.3ms면 되고 진짜 숙제는 데이터입니다 → /1079 (12/27 JP 요청 "티스토리와 트윗에 올림 되겠다". 같은 방법, 4조각, DKAPTCHA 한 번에 통과. 트윗은 링크 포함 280자를 넘어 "idea" 빼고 about→~ 로 줄임. 트윗 /status/2137144119352811904)
  - 2026-12-27 애니메이션을 '역공학'해서 괴물에게 옮긴다는 RAA, 직접 돌려 보니 평범한 리타깃팅이고 발 처리는 진짜 잘합니다 → /1080 (12/27 JP 요청 "올려". 같은 방법, 3조각. DKAPTCHA 두 번 시간 초과로 실패, 세 번째 통과. 트윗 /status/2137155550123045119)
  - 2026-12-27 AI가 머티리얼 그래프를 깔끔하게 정리해 준다고? UE Material Cleanup 스킬을 언리얼 5.2에서 돌려 보니 → /1081 (12/27 JP 요청 "올려". 같은 방법, 3조각. DKAPTCHA 한 번 시간 초과, 두 번째 통과. 트윗 /status/2137155701952655565)
  - 2026-12-28 삼각형은 그대로 두고 '우리'만 흔든다, AMD 사면체 케이지로 움직이는 물체 레이 트레이싱하기 → /1082 (12/28 JP 요청 "올려". 같은 방법, 5조각. DKAPTCHA 첫 번째는 세션 재시작 사이 시간 초과, 두 번째는 답 "산" 을 쓰고 Enter 친 뒤 제출 → 알림만 뜨고 실패. 세 번째는 답을 slowly 로 입력해 버튼이 켜지면 Enter 없이 바로 제출 → 통과. Enter 를 치지 말 것. 트윗 /status/2137345353795920373)
  - 2026-12-30 빛을 기억하는 작은 신경망, 신경망 빛 캐시(NRC)와 셰이더 속 행렬 하드웨어 벤치마크 → /1083 (12/30 JP 요청 "둘 다 올려". 클라우드 브라우저 HTML 모드, 6조각(약 1,900자씩). jpcorps.com 이 프록시에 막혀 pip `hugo` 로 그 글만 미니 사이트로 빌드(style partial 을 빈 파일로 덮어 Dart Sass 회피). DKAPTCHA 는 답 입력 뒤 버튼이 꺼져 있으면 End 키 한 번 → 켜지면 바로 제출, 한 번에 통과. 트윗 /status/2138165640846278987)
- 2026-12-31 종이를 쌓아 만든 3D, 정말 GPU를 많이 먹을까: 스프라이트 스택킹과 복셀 메시를 같은 장면으로 세어 보니 → /1084 (12/31 JP 요청 "둘 다 올려". 클라우드 브라우저 HTML 모드, 5조각. 발행 뒤 지도 DKAPTCHA 한 번에 통과. 트윗 /status/2138437907224342921)
- 2027-01-02 유니티 URP가 HDRP 몫까지 떠안는다? 새 그래픽 기능 네 가지 미리 보기 → /1086 (1/2 JP 요청 "트윗·티스토리도 올료". 클라우드 브라우저 HTML 모드, 6조각. 로그인이 풀려 카카오 간편로그인 저장 계정으로 다시 들어감. 지도 DKAPTCHA 한 번에 통과. 이 글부터 트윗 링크는 jpcorps.com 말고 티스토리 주소(JP: "앞으로도 주욱"). 트윗 /status/2139204234935406884)
- 이후 글은 노트북의 매일 글 쓰기 작업이 push 직후 `tistory_autopost.py` 로 바로 올리고 위 목록에 덧붙인다(2026-11-29 부터, `LAPTOP_SETUP.md`). 밀린 글은 JP 가 요청할 때만 올린다. 어떤 글을 올릴지 말하지 않으면 `TISTORY_CROSSPOST.md` 의 "어떤 글을 올릴지 정하기" 대로 안 올린 글을 번호로 추천한다.

## 감시 알림 (2026-12-05 추가)

- 노트북 예약 작업이 '일시 중지' 상태여서 11-30 이후 글이 안 올라간 걸 JP 가 뒤늦게 발견한 일이 계기. 노트북이 꺼져 있어도 알 수 있게 **GitHub Actions** 에 감시를 뒀다.
- `.github/workflows/watchdog.yml` 이 매일 10:00 KST 에 `automation/watchdog.py --issue` 를 돌린다. 수동 실행은 Actions 탭의 'Watchdog' → Run workflow.
- 검사 두 가지: (A) 오늘(KST) 날짜의 테크니컬 아트 글이 저장소에 있는가, (B) 최근 3일 글의 제목이 티스토리 공개 RSS(`chulin28ho.tistory.com/rss`)에 있는가. 로그인이 필요 없다.
- 문제가 있으면 저장소에 `[감시] ...` 이슈가 열리고(같은 날 같은 종류는 한 번만), 작업이 실패로 표시된다. GitHub 알림 메일이 JP 에게 간다. 해결되면 이슈를 닫는다.
- 티스토리 RSS 제목은 `&amp;mdash;` 처럼 이중 이스케이프돼 있다(`watchdog.py` 의 `norm()` 이 풀어서 비교). RSS 에는 최근 10편만 있다.
- 시험: `python automation/watchdog.py --today 2026-12-04` 처럼 날짜를 바꿔 본다. 노트북 쪽 Windows 알림(`tistory_autopost.py`)은 그대로 있고, 이건 그것과 별개의 외부 감시다.

## 2026-12-06 클라우드 예약 작업이 다시 켜져 있었음
- 07:17 에 클라우드 예약 작업 "jpcorps 테크니컬 아트 하루 한 편"(trig_01DYE2T2tp1LLuHajWfrsVkB)이 돌았다. 2026-12-05 18:01 KST 에 설정이 바뀐 기록이 있어, 노트북 작업을 다시 켤 때 이것도 같이 켜진 것으로 보인다. 그 실행은 중복 방지로 글을 쓰지 않고 JP 에게 알림만 보냈다. 끄는 건 JP 몫.
- 같은 세션에서 JP 가 ben3d.ca GTA 6 렌더링 글로 써 달라고 해서 `2026-12-06-gta6-rendering-what-we-know.md` 를 씀(클라우드에서 직접). 티스토리에는 아직 안 올림.
- ben3d.ca 는 클라우드 프록시가 curl 을 403 으로 막고, 이미지 주소는 WebFetch 도 PROVENANCE_REQUIRED 로 막혔다. 본문 WebFetch 로 받은 `ben3d.ca/api/images?...&hash=...` 주소를 그대로 썼고 직접 열어 확인은 못 했다.
- 같은 세션 두 번째 요청: arXiv 2605.17557 신경망 헤어 G 버퍼 AA 논문 → `2026-12-06-neural-hair-gbuffer-antialiasing.md`. arXiv HTML 은 WebFetch 가 텍스트로만 돌려줘 그림 주소가 안 나온다. 프로젝트 페이지(theo-wu.github.io/NeuralHairGAA)는 처음엔 PROVENANCE_REQUIRED 였는데, 논문 제목으로 WebSearch 해서 결과에 나온 뒤 열렸다. teaser.jpeg, static.jpg 를 걸었고(curl 은 프록시 403 이라 직접 확인 못 함), 설명 그림 2장은 matplotlib 로 직접 그림(`static/images/tech-art/neural-hair-gbuffer-aa/`).

### 2026-12-07 PSSR 글을 쓰며
- SIGGRAPH Advances 발표 자료(PDF)는 크기가 커서 웹 읽기 도구가 못 읽는 경우가 있다(10MB 제한). 5MB 쯤인 PDF 는 저장된 파일을 PyMuPDF(`pip install pymupdf`, `import fitz`)로 `get_text()` 하면 발표자 노트 글자가 나온다. 슬라이드 그림은 글자로 안 나오니 개념 그림은 직접 만든다(`static/images/tech-art/pssr-upgrade/make_figures.py`, 글꼴은 'Malgun Gothic').
- matplotlib 로 그림을 만들 때 로그 눈금의 마이너스 기호가 깨지면 눈금 글자를 직접 지정한다.
- 2026-12-07: gamemakers.jp Digital Dragons 2026 기사(2026_12_06_152991)는 강연 영상 3편 소개뿐이라 글감으로 얇다. 유튜브는 클라우드 WebFetch 가 PROVENANCE_REQUIRED 로 막혔다. JP 가 "하루에 하나씩 깊게"라고 해서 강연 3편을 requests.md 에 넣었다(매일 작업이 하루 한 편씩 처리).
- 2026-12-07 22:22 KST: 클라우드 예약 작업(trig_01DYE2T2tp1LLuHajWfrsVkB)이 손으로 실행됐다. 오늘 글(PSSR)이 이미 있고, requests.md 의 Digital Dragons 강연은 유튜브가 클라우드에서 막혀 못 읽으므로 글을 쓰지 않고 알림만 보냈다. 이 예약 작업은 아직 켜져 있으니 JP 가 꺼야 한다.
- 2026-12-09 07:17 KST: 클라우드 예약 작업(trig_01DYE2T2tp1LLuHajWfrsVkB)이 또 정해진 시각에 돌았다. 중복 방지로 글을 쓰지 않고 알림만 보냈다. 이 시각 저장소에 12-08 글이 없다(노트북 작업이 12-08 에 안 돌았을 수 있음). 12-09 글은 노트북이 같은 시각에 쓰는 중일 수 있다.
- 2026-12-09: 위 알림 뒤 JP 가 "올려"라고 해서 클라우드에서 12-09 글을 씀: gpfault.net 'What is Roughness Really?' → `2026-12-09-what-is-roughness-really.md`. requests.md 맨 위 CDPR Cloj 강연은 유튜브가 클라우드에서 막히고(curl 403) 글로 정리된 자료도 검색에 없어 그대로 남겨 둠. 노트북이 오늘 따로 글을 올렸다면 12-09 글이 두 편이 될 수 있다.
- 글감 찾기 요령: Graphics Programming Weekly 최근 호(jendrikillner.com/post/graphics-programming-weekly-issue-NNN/)를 web-fetch 로 읽으면 후보가 빨리 모인다. 12-09 기준 465호까지 봄. 남은 후보: 'Being Preemptive With UDIM Atlases'(real-mrbeam.github.io), 'SSS and The Tricky Play of Albedo Remapping'(LinkedIn, 열리는지 확인 필요).
- 클라우드에는 Malgun Gothic 이 없다. matplotlib 글꼴 후보에 'Noto Sans CJK KR' 을 넣으면 된다. numpy 2.x 에는 np.trapz 가 없고 np.trapezoid 다. gpfault.net 이미지는 curl 이 프록시에 막혀 직접 확인 못 했고 web-fetch 로 읽은 본문의 주소를 그대로 씀.
- 2026-12-10 07:17 KST: 클라우드 예약 작업(trig_01DYE2T2tp1LLuHajWfrsVkB)이 또 정해진 시각에 돌았다. CLAUDE.md 대로 매일 글은 노트북 몫이라 중복 방지로 글을 쓰지 않고 알림만 보냈다. 이 예약 작업은 아직 켜져 있다(끄는 건 JP 몫).
- 2026-12-10 저녁: JP 요청으로 언리얼 데브 데이 판교(2026-12-04) 강연 4부작을 기존 녹음 정리(`D:\googleDrive\언리얼_강연_정리\언리얼_강연_4부작_정리.md`)와 공식 발표 PDF 4종으로 보강해 4편으로 발행함. (녹음 오타였던 ROAR 를 공식 슬라이드 기준 Lore 로 교정, 슬라이드 이미지 총 131장 첨부)
  - 1편: `content/posts/2026-12-10-unreal-dev-day-1-journey-to-ue6.md` (`static/images/tech-art/unreal-dev-day-1-ue6/`, 33장)
  - 2편: `content/posts/2026-12-10-unreal-dev-day-2-unreal-mcp.md` (`static/images/tech-art/unreal-dev-day-2-mcp/`, 36장)
  - 3편: `content/posts/2026-12-10-unreal-dev-day-3-physics-anim-mcp.md` (`static/images/tech-art/unreal-dev-day-3-anim/`, 33장)
  - 4편: `content/posts/2026-12-10-unreal-dev-day-4-lumen-troubleshooting.md` (`static/images/tech-art/unreal-dev-day-4-lumen/`, 29장)
- 2026-12-11 07:17 KST: 클라우드 예약 작업(trig_01DYE2T2tp1LLuHajWfrsVkB)이 또 정해진 시각에 돌았다. 중복 방지로 글을 쓰지 않고 알림만 보냈다. 이 시각 저장소에 12-11 글은 아직 없다(노트북이 같은 시각에 쓰는 중일 수 있음). 이 예약 작업은 아직 켜져 있다(끄는 건 JP 몫).
- 2026-12-12 07:17 KST: 클라우드 예약 작업(trig_01DYE2T2tp1LLuHajWfrsVkB)이 또 정해진 시각에 돌았다. 중복 방지로 글을 쓰지 않고 알림만 보냈다. 이 시각 저장소에 12-11·12-12 글이 없다(노트북 매일 작업이 12-11 에 안 돌았을 수 있음). 이 예약 작업은 아직 켜져 있다(끄는 건 JP 몫).
- 2026-12-13 07:17 KST: 클라우드 예약 작업(trig_01DYE2T2tp1LLuHajWfrsVkB)이 또 정해진 시각에 돌았다. 중복 방지로 글을 쓰지 않고 알림만 보냈다. 저장소에 12-08·12-11·12-13 매일 글이 없다(12-12 글 6편은 JP 요청 X 북마크 검증 글). 노트북 매일 작업이 며칠째 안 돌고 있을 수 있으니 노트북 쪽 기록 확인이 필요하다. 이 예약 작업은 아직 켜져 있다(끄는 건 JP 몫).
- 2026-12-14 07:17 KST: 클라우드 예약 작업(trig_01DYE2T2tp1LLuHajWfrsVkB)이 또 정해진 시각에 돌았다. 중복 방지로 글을 쓰지 않고 알림만 보냈다. 이 시각 저장소에 12-14 글은 없다(노트북이 같은 시각에 쓰는 중일 수 있음). 이 예약 작업은 아직 켜져 있다(끄는 건 JP 몫).
- 2026-12-14 (클라우드, JP 요청 "클라우드에서 올려"): 12-14 글이 없어 클라우드에서 씀. requests.md 맨 위 CDPR Cloj 강연은 여전히 유튜브가 클라우드에서 막혀 남겨 둠. GPW 466호의 'Hölder Dither'(arXiv 2611.39169) → `2026-12-14-holder-dither-artistic-hatching.md`. arxiv.org 는 curl 이 프록시 403 이지만 WebFetch 로 PDF 본문은 읽힘. 원문 그림 주소는 못 얻어서 그림 6장을 전부 직접 만듦(`static/images/tech-art/holder-dither/make_figures.py`, numpy+PIL+matplotlib, 클라우드에는 한글 글꼴이 없어 그림 글자는 영어). 측정: 연필 두 자루·밝기 0.5 에서 p 에 따라 검정 비율 25%(min)부터 75%(max)까지 변함. 티스토리에는 아직 안 올림.
- 2026-12-16 07:17 KST: 클라우드 예약 작업(trig_01DYE2T2tp1LLuHajWfrsVkB)이 또 정해진 시각에 돌았다. 중복 방지로 글을 쓰지 않고 알림만 보냈다. 이 시각 저장소에 12-15·12-16 매일 글이 없다(노트북 매일 작업이 12-15 에 안 돌았을 수 있음). 이 예약 작업은 아직 켜져 있다(끄는 건 JP 몫).
- 2026-12-17 07:21 KST: 클라우드 예약 작업(trig_01DYE2T2tp1LLuHajWfrsVkB)이 또 정해진 시각에 돌았다. 중복 방지로 글을 쓰지 않고 알림만 보냈다. 이 시각 저장소에 12-17 글은 없다(노트북이 같은 시각에 쓰는 중일 수 있음). 12-15 글도 여전히 없다. 이 예약 작업은 아직 켜져 있다(끄는 건 JP 몫).

### 2026-12-18 데일리 글 (코흐 눈송이 접기 SDF)
- 09:41 클라우드 루틴이 글을 썼지만 저장소 쓰기 권한이 없어 push 실패, 글도 안 남았다. JP 요청("오늘 올려")으로 X 북마크 스레드가 다시 써서 push 했다. 그 뒤 메인 채팅이 루틴 세션에 저장소를 붙였으니 12-19 루틴 push 가 되는지 확인할 것.
- 이 클라우드 세션에서는 moderngl EGL 이 안 된다(libEGL 없음). `xvfb-run -a python3 ...` 로 X 디스플레이를 띄우고 `moderngl.create_standalone_context()`(GLX) 를 쓰면 된다.
- 코흐 곡선을 "가운데 좌우 접기 + 1/3 지점 120도 선 접기 + 3배" 로 접으면, 선분 3,072개(레벨 5)를 다 잰 거리와 float 오차(4e-7) 안에서 같았다. 원문(삼각형 조각 접기)은 모서리에서 과소 추정으로 정정됨.
- mattkeeter.com 은 프록시가 curl 을 막는다(403). 원문 그림 주소는 WebFetch 가 알려 준 상대 경로(best.png)를 붙여 썼다.

### 2026-12-19 데일리 글 (크로스라이트 헐 해 그림자)
- 10:43 루틴이 같은 글감으로 썼지만 push 권한이 없어 실패, 글도 안 남음. JP 요청("여기서 올려")으로 채널 스레드가 처음부터 다시 씀.
- 원문은 GPW 467호의 FirstFinal Studio 인터랙티브 페이지. 공식·소스 코드·날짜가 없다. 휨 공식(z/(z+k), k=12m 고정)과 벽마다 같은 폭 나누기는 내 해석. 그림 6장은 numpy+matplotlib 로 직접 계산(`static/images/tech-art/crosslight-hull/make_figures.py`, 실행 약 40초, pip 로 matplotlib 설치 필요).
- 측정: 해가 옆·뒤 35도면 3m 텍셀 0.35에서 0.6cm(CSM 1024×4 는 2.4cm), 픽셀은 절반. 해가 앞쪽 10도면 맨 끝 벽 하나만 남아 14.6cm 로 평평(6배 나쁨). CSM 시야 안 텍셀 26에서 38%, 보이는 땅 9%. 크로스라이트 보이는 땅 56에서 66%.
- 이 클라우드 세션에서 jpcorps.com 은 프록시가 막는다(403). 배포 확인은 GitHub Actions 결과로 함.
- 2026-12-19 (클라우드 스레드 + JP 의 PC 크롬, JP 요청 "PC로 CDPR 강연 써"): requests.md 1번 CDPR Cloj 강연 → `2026-12-19-cdpr-cloj-multilayer-cloth.md`. 유튜브는 클라우드에서 막혀 Claude in Chrome(JP PC)으로 열었다. 자막은 captionTracks baseUrl fetch 가 빈 응답(토큰 필요)이라 안 되고, 설명란 '스크립트 표시' 버튼을 눌러 패널의 innerText 를 읽으면 48분 전체가 한 번에 나온다(javascript_tool 은 문자열을 1000자에서 자르니 배열로 나눠 받는다). 슬라이드 공개본은 없어 그림 6장은 전부 직접(`static/images/tech-art/cdpr-cloj/make_figures.py`, numpy+matplotlib, 실행 약 8초): 궤도 순서/고정 스텝, 제약 도식, LRA 커튼 늘어남(1.15m vs 1.00m), 2D 성긴 에어 메시 고리(충돌만이면 빠져나감), 레이어드 도식, 메모리 배치. 연사가 말한 Odin 솔버 GitHub 주소는 못 찾아 링크 안 넣음. 티스토리·트윗은 안 올림.

### 2026-12-19 북마크 테스트 (SH6 / H-basis H6 방향별 두께 베이킹, @guycalledfrank·@dbagrat)
- 슬라이드 확인: 일반 SH 가 아니라 Habel & Wimmer 2010 H-basis H6 (1, y, 2z-1, x, xy, x²-y²), RGBA8+RG8 128×128.
- 재현: 수식 리본 도넛(꼬인 타원 단면, 두께 0.12~0.68), 256×64 텍셀 × 안쪽 반구 256방향 광선, GLSL(xvfb moderngl llvmpipe) 굽기 2.7초. 분석·그림 numpy/PIL. 스크립트 /home/claude/sh6 (세션 한정).
- 결과(σ=3 투과량 RMSE): 1개 0.254, 4개 0.187(=SH 1차와 동일), H6 0.166, H6 8비트 0.166, 8개 0.157, SH9 최소제곱 0.146. 화면 평균 오차 1개 0.108, 4개 0.086, 6개 0.075, 8개 0.067.
- 얇은 리본 텍셀에선 H6(0.131)가 H4(0.126)보다 나쁨: 두께 기준 투영이라 투과량 기준 개선 보장 없음, 엉뚱한 밝은 줄.
- 글의 GLSL h6Thickness 는 렌더 셰이더에 넣어 행렬 버전과 비교, 최대 차이 1/255.
- 원글 이미지는 pbs.twimg.com 직접 링크(클라우드 curl 막힘, JP 크롬으로 확인).
### 2026-12-19 텐센트 SIGGRAPH Asia 2026 / NDGI 글 (JP 요청, 데일리와 별개)
- 텐센트 발표 3개(Motus, MagicLomix 3DGS 엔진, MagicDawn NDGI) 중 논문이 있는 건 NDGI(CVPR 2026, arXiv 2604.12625)뿐. 나머지는 기사·부스뿐이라 수치 근거가 없다.
- 클라우드에서 torch 는 PyPI 의 `pip install torch` 로 깔린다(download.pytorch.org 는 프록시가 막음). matplotlib 도 pip 로 설치. 한글 글꼴이 없어 그림 글자는 영어.
- 축소판 실험(`static/images/tech-art/tencent-ndgi/ndgi_toy.py`, CPU 몇 분): 128 타일 26장 → 36KB(0.68bpp)에서 BC 흉내 학습 43.8dB, 학습 뒤 BC 33.1dB, 4장 보간 19dB. 학습 안 한 13:30 은 신경망 29.5dB < 두 장 섞기 37.0dB.
- magicdawn.tencent.com, img.3dmgame.com, arxiv.org 는 curl 이 프록시 403. 원문 그림 주소는 WebFetch 로 읽은 본문 주소를 그대로 썼고 직접 열어 확인은 못 함.

### 2026-12-20 데일리 글 (Cronos 스위치 2 이식 강연, requests.md 요청 글)
- 채널 스레드가 씀. 유튜브는 클라우드에서 막혀 JP PC 크롬으로 열었다. 이번엔 '스크립트' 버튼을 누르면 `ytd-transcript-segment-renderer`/`transcript-segment-view-model` 333개가 바로 나왔다(innerText 를 950자씩 배열로 나눠 받음).
- **유튜브를 JP PC 크롬으로 열면 영상이 자동 재생돼 JP 컴퓨터에서 소리가 난다(JP 가 "왜 말하냐"고 함).** 열자마자 JS 로 `document.querySelector('video').muted=true; .pause()` 하고, 자막을 읽었으면 탭을 바로 닫는다.
- 발표 PDF 는 강연 끝 QR 코드로만 공개돼 못 구함. 그림 4장은 직접 계산(`static/images/tech-art/cronos-switch2/make_figures.py`, numpy+matplotlib, 몇 초).
- 이 클라우드 세션에는 한글 글꼴 'WenQuanYi Zen Hei' 가 있어 matplotlib 그림에 한글을 쓸 수 있었다(matplotlib 는 pip 설치 필요). i.ytimg.com 썸네일은 프록시 403.
- 모형 결과: 집 144채, 묶음 경계 12번 검사 → 96채 그림, 집마다 118번 검사 → 20채. 동적 해상도(3프레임 지연) 장면 급변 시 최대 60ms, 22프레임 초과, 고정 해상도는 픽셀 비율 0.42 로 초과 없음.
- requests.md 남은 항목: 1시간 GPU 최적화 강좌(WJU_wdsyr2w) 하나.

### 2026-12-22 OpenAI GPT-Ada 게임 개발 글 (JP 요청, 데일리와 별개)
- 원문 OpenAI 블로그(2026-12-21). 수치 확인: 4시간은 '나무 투구'(아티스트면 며칠), '꼬박 한 주'는 그 정도 디테일 에셋 일반, 오리는 큰 조각 16 + 작은 조각 37, 이후 약 600개. "1주일 일을 4시간에"로 합쳐 말하면 틀림.
- cdn.openai.com, images.ctfassets.net 은 이 클라우드 세션에서 프록시 403. 원문 그림 주소(스카이, 다락방)는 WebFetch 본문에서 읽은 그대로 썼고 직접 열어 확인은 못 함. 대표 이미지는 직접 만든 그림.
- 그림 10장 직접(`static/images/tech-art/gpt-ada-game-dev/make_figures.py`, `make_figures2.py`, numpy+matplotlib, 한글 글꼴 WenQuanYi, 몇 초).

## 2026-12-22 GPC 2026 노 맨즈 스카이 물 글 (JP 요청, 초안)
- 글: content/posts/2026-12-22-gpc-2026-nms-water-on-a-sphere.md, 그림 14장 static/images/tech-art/gpc2026-nms-water/make_figures.py (+ 게임메이커즈 기사 이미지 2장 핫링크).
- GPC 슬라이드 PDF(static.graphicsprogrammingconference.com)와 gamemakers.jp 는 클라우드 curl 이 프록시 403. WebFetch 도 PDF 가 너무 커서 실패. 해결: 아카이브 페이지의 Google Drive 링크를 클라우드 브라우저로 열고(창 1920x992, 50% 확대), 문서 클릭 후 PageDown 을 여러 번 누르고 browser_snapshot(ref=문서, offset) 으로 렌더된 쪽 글자를 읽으면 된다. 그림만 있는 쪽은 글자가 없다.
- 서브노티카 2 발표는 PPTX 220MB 라 못 읽고 기사 요약 기준으로만 썼다(본문엔 "기사 요약 기준"이라고만 표기).
- matplotlib: pip install 필요, 폰트 'WenQuanYi Zen Hei'. 유니코드 마이너스(−)는 이 폰트에 없음 → ASCII '-' 를 쓰고, 로그축은 xticklabels 를 직접 지정.
- 함정: front matter date 가 push 시각보다 미래면 Hugo 가 글을 빼고 빌드한다(404). date 는 반드시 지금보다 앞 시각으로.
- 2026-12-22 GPC 2026 서브노티카 2 물속 조명 글(2026-12-22-gpc-2026-subnautica2-underwater-lighting.md, 그림 6장 `static/images/tech-art/gpc2026-subnautica2-lighting/make_figures.py` + gamemakers 기사 그림 2장).
  - 슬라이드 PPTX(220MB)는 curl 403 이라 못 읽고 발표 영상 자막으로 썼다. 클라우드 브라우저의 YouTube 는 "봇이 아닌지 확인" 로그인 요구로 막힘 → JP Chrome 으로 읽음.
  - JP Chrome 에서 자막 읽기: 설명란 펼치기 → 아래쪽 "스크립트 표시" 버튼까지 scroll_to 후 클릭 → ytd-transcript-segment-renderer(또는 transcript-segment-view-model) 텍스트 모으기. caption baseUrl fetch 는 빈 응답, get_transcript 는 400. javascript_tool 은 문자열 하나를 1000자에서 자르니 990자 조각 배열로 돌려받을 것.
  - gamemakers.jp, i.ytimg.com, jpcorps.com 은 curl 프록시 403. gamemakers 이미지 주소는 WebFetch 로 얻음.
  - 사이트 내부 링크는 /posts/<파일명>/ 꼴(/p/ 아님).
- 2026-12-22 GPC 2026 007 퍼스트 라이트 프레임 분석 글(2026-12-22-gpc-2026-007-first-light-frame-breakdown.md, 그림 7장 `static/images/tech-art/gpc2026-007-frame/make_figures.py`).
  - GPC 슬라이드 PDF 는 curl 403 이지만 **WebFetch 로 PDF URL 을 직접 읽으면 내용이 나온다**(쪽별 요약, 세부 숫자는 질문을 좁혀 다시 물으면 줌). PPTX 는 이 방법 안 해 봄.
  - 원문 그림: gamemakers 기사에 007 그림이 없고 슬라이드 그림은 걸 주소가 없어 원문 그림은 넣지 않았다.
  - 12-22 JP: 원문 그림 걸 주소가 없으면 유튜브 영상을 넣으라 해서 007·서브노티카 2 글에 {{< youtube >}} 임베드 추가. WRITING_GUIDE 에도 적음.
- 2026-12-22 밤: GPC 2026 킵퍼 Essence(SDF 모프) 글 `2026-12-22-gpc-2026-keeper-essence-sdf-morphing.md`. 슬라이드 PDF 는 WebFetch 로 읽어도 글자가 적어(그림 위주) 내용이 얇았고, 자료는 JP Chrome 으로 유튜브 스크립트 패널을 JS 로 열어 읽음(한국어 UI 라 버튼 글자가 '스크립트', '더보기'; javascript_tool 은 문자열 1000자에서 잘리니 950자 조각 배열로 돌려받기). gamemakers 기사엔 킵퍼가 없어 원문 그림은 유튜브 임베드만. 그림 7장 `static/images/tech-art/gpc2026-keeper-essence/make_figures.py`.
- 2026-12-23 새벽: GPC 2026 어쌔신 크리드 블랙 플래그 RTGI 글 `2026-12-22-gpc-2026-ac-black-flag-rtgi.md`. 자료는 WebFetch PDF 요약 + JP Chrome 유튜브 스크립트(킵퍼와 같은 방법). 그림 7장 `static/images/tech-art/gpc2026-acbf-rtgi/make_figures.py`. 슬라이드 숫자(ms)는 그대로 옮기고 그림만 새로 그림.

### 2026-12-23 북마크 테스트 #71 (@Grummz "동영상 하드웨어로 천 시뮬 가속")
- 글: `content/posts/2026-12-23-cloth-video-compression-test.md`, 그림·코드 `static/images/tech-art/bookmark-test-cloth-video/` (`cloth_video_test.py` 약 40초, `figs.py` 4초, numpy+matplotlib+ffmpeg).
- @Grummz 는 Doug McNabb(@mcnabbd) 12/9 글을 인용하며 '가속'이라고 잘못 옮김. 원작자 본인이 답글로 "결과 저장 방법이 맞다"고 함. 데모: firstfinal.studio (클라우드 curl 은 프록시 403, JP 크롬으로 열어 확인).
- 데모 실제 파일: dress_geom_12b_hilo.mp4 288x216 H.264 High 8비트(96x72 격자, x|y|z 3열 x 거친값/cos/sin 3행, phase_k 6), dress_gi.mp4 96x72. scene_meta.json 에 코덱 비교표 있음.
- 내 수건(64x64, 90프레임) 결과: 4:2:0 RGB 20.6mm, 4:4:4 4.9mm, 흑백 타일 8비트 5.4mm, 10비트 HEVC 3.0mm, 위상 8비트 0.57mm(311KB).
- 원작 스레드의 '98.5% 0, 205배' 숫자는 'Neon'(AI 도우미로 보임) 답변이라 확인 안 함. 크롬은 브라우저 2개 연결, Browser 1 사용. JP 규칙대로 fps 는 재지 않음.

### 2026-12-25 북마크 테스트 #38 NeDO 뉴럴 천 시뮬 (JP: "클라우드에서 돌려")
- 글: `content/posts/2026-12-25-nedo-neural-cloth-test.md`, 그림·패치 `static/images/tech-art/bookmark-test-nedo/` (orig_tweet.jpg 는 클라우드 브라우저로 X 글 캡처를 이어 붙임, 좋아요 줄은 뺌).
- NVIDIA GPU 가 없는 클라우드에서 CPU 로 돌림. torch 는 PyPI(download.pytorch.org 는 프록시 403), warp-lang CPU 실행 가능. 막히는 곳: Triton 충돌 쿼리 → `nedo/collision/cpu_query.py` 를 새로 짬(cKDTree). 패치는 `nedo_cpu_port.patch`.
- **함정**: 모서리-모서리 거리 함수를 옮길 때 `denom > edge_eps(1e-5)` 로 평행 판정하면 EE 쌍 27% 가 빠져 겹 사이가 뚫린다. 원래 hash_kernels.segment_distance 와 똑같이(denom > 0) 해야 함. 고친 뒤 뚫림 0.
- 사람 옷 예제 장면은 Dropbox(프록시 403)라 못 받음. zhoujingyu.com 은 curl 403 이지만 WebFetch 와 클라우드 브라우저로는 열림(이미지 주소는 WebFetch 로 얻어 핫링크).
- pyvista 오프스크린 렌더: `apt-get install libosmesa6 libegl1` 필요. 렌더/검사 스크립트는 세션 작업 폴더에만 있었음(intersect_check.py 만 static 에 올림).
- CPU 속도: 3겹 3,750삼각형 150스텝 약 1분, 5겹 2.5만 삼각형은 접촉이 늘면 스텝당 10초 이상. 6초짜리 원래 구 장면은 몇 시간 걸려 시간을 줄인 장면으로 돌림. 속도 비교는 하지 않음.

### 2026-12-26 데일리 글 (Digital Dragons 2026 '1시간 GPU 최적화 강좌', requests.md 마지막 요청 글)
- 채널 스레드가 씀. 유튜브는 JP PC 크롬으로 열어 바로 음소거·정지 후, JS 로 설명란 펼치기 → '스크립트' 버튼 클릭 → transcript-segment 378개를 window 변수에 모아 950자 조각 배열로 받음(약 4만 자, 네 번 호출). 다 읽고 탭 닫음.
- 연사 회사 이름은 자막으로 확실치 않아 본문에 안 씀("이식·외주 스튜디오"로만).
- 그림 7장 전부 직접(`static/images/tech-art/gpu-optimization-course/make_figures.py`, numpy+matplotlib, 약 18초). 장난감 파이프라인(가 30/100%, 나 블렌딩 100%, 다 작은 드로우 200개+전환 39%), 2x2 쿼드 효율(변 64px 94%, 8px 65%, 4px 49%, 8배 길쭉 16px 48%), 타일 분배(작은 삼각형 60장 한자리 → 한 클러스터 96%), 대역폭 덧그리기(PC 506, 퀘스트 3 급 18).
- requests.md 요청 글감은 이제 없음.

### 2026-12-26 X 북마크 #92 NVIDIA NTC 직접 검증 (2026-12-26-nvidia-ntc-neural-texture-test.md)
- 연결된 PC 가 GPD(Radeon 890M)라 NTC 압축기(NVIDIA 튜링+ CUDA 필요)를 못 돌림 → JP "클라우드로 해" → TSNC 때처럼 논문 구조를 JAX CPU 로 다시 만듦(`static/images/tech-art/bookmark-test-nvidia-ntc/ntc_mini.py`, 1024 크기 8,000번 학습 약 15분, 설정 3개 병렬).
- 결과(2K 환산): BC7+BC5+BC7 12MB 40.4dB / NTC 5비트 2.5MB 32.4dB / 1비트 0.51MB 28.7dB / 1/4 해상도 BC 0.75MB 26.2dB.
- 트윗의 "16배 텍셀·VRAM 30% 절감"은 5비트×16=80비트(BC 24비트의 3.3배)라 모순, 약 1비트 지점에서만 성립.
- pbs.twimg.com 은 프록시에 막힘 → 트윗 이미지는 JP 크롬 스크린샷으로 받음.
- 12/27 JP OK 받고 트윗(/status/2136975810753962090)·티스토리(/1077) 올림.

### 2026-12-26 X 북마크 #50 BG3식 오클루전 컷아웃 직접 검증 (2026-12-26-bg3-occlusion-cutout-ue5-test.md)
- JP "1번은 1번컴에서 해" → 1번컴(jpcorp, RTX 3080, UE 5.2.1)의 Claude Code 원격 세션에 send_message 로 맡김. JP 메시지가 10분 넘으면 interpreted_user_request 가 거절되니 ask_to_message_session 카드로 JP 허락을 받음.
- 1번컴 세션이 결과(PNG 22장, 스크립트, perf CSV, 메모.txt)를 작업 브랜치에 push → 클라우드에서 figs.py 로 비교 그림·설명 그림 생성(Noto Sans CJK, `apt-get install fonts-noto-cjk`, pip matplotlib). 원본 PNG·CSV(약 38MB)는 main 에 안 올리고 작업 브랜치에만 둠.
- 결과: 불투명 6.57ms / 하드 6.87 / 디더 6.93ms(+0.3~0.4ms). 그냥 마스크하면 그림자 패스도 뚫려 벽 그림자 깨짐 → Shadow Pass Switch 로 그림자는 1 고정. 비스듬한 카메라에서 옆 벽 위 모서리가 같이 잘림. 디더는 TSR 게임 화면에서만 매끄러움.
- 원작(@artofsully)은 구 레이캐스트+구 마스크, 이번엔 화면 원+깊이 비교로 다르게 함(글에 밝힘). 고정 카메라만, 매 프레임 갱신 블루프린트 없음.
- 트윗 이미지는 1번 PC 크롬 스크린샷을 잘라 씀(pbs.twimg.com 프록시 막힘).

### 2026-12-26 X 북마크 #49 Hy3D PolyGen 3.0 직접 검증 (2026-12-26-hy3d-polygen3-test.md)
- 비공개 모델이라 Hunyuan 3D Studio 웹(3d.hunyuan.tencent.com/studio/creation/poly = 低模拓扑, /studio/creation/model/low = 图生低模)을 JP 크롬(Browser 2cb7, JP 계정 로그인)으로 씀. 무료 하루 5번. 업로드 한도 3.8MB(크롬 file_upload 한도).
- 면 수 칸은 모델을 바꾸면 20000 으로 돌아감 → 4000 다시 입력하고 Tab. 자적응면수(自适应面数) 스위치는 꺼야 숫자가 먹음. 생성 버튼 '立即生成', 진행 중 '生成中'.
- 결과는 COS(tts-1258344706.cos.ap-guangzhou.myqcloud.com/3DGameStudio/...)에 .fbx/.png/.txt 로 나옴. .txt 는 JSON {verts, faces(다각형 인덱스)}. 클라우드 curl 은 프록시 403, JS 로 큰 데이터를 밖으로 빼는 것도 막힘 → 페이지 안에서 JS 로 분석하고 작은 JSON 요약만 받음. 업로드한 GLB 도 같은 COS 에 올라가니 페이지 안에서 파싱해 정답으로 씀.
- 페이지 주소를 바꾸면(navigate) window 에 둔 분석 함수가 날아감. 다시 정의해야 함.
- 결과(4000 쿼드): 상자 V3.0 22초 쿼드 87.7% 평균오차 0.9mm/2m, flash 13초 94.5% 0.4mm, 아르마딜로 19초 74.5%(4가 점 47%) 키의 0.2%, 사진→로우폴리 24초 90.1% 비율 맞음·관통 구멍은 34cm 홈·뒷면 홈 사라짐. 비교 QEM(pymeshlab, libopengl0 apt 필요): 상자 0.5mm, 아르마딜로 0.1%.
- 그림 `static/images/tech-art/bookmark-test-polygen3/make_figures.py` (src/ 의 캡처·렌더로 7장).

### 2026-12-27 데일리 글 (엔비디아 숲 패스 트레이싱 데모, GPW 468호)
- 채널 스레드가 씀. 원문은 GitHub NVIDIA-RTX/Whitepapers 의 forest_blog README. github.com 은 WebFetch 가 robots 로 막지만 **raw.githubusercontent.com 은 curl 로 열린다**(README, SVG). 다른 저장소라 gh api 는 막힘.
- 원문 PNG 는 Git LFS 라 raw 주소가 131바이트 포인터다. **media.githubusercontent.com/media/<owner>/<repo>/main/<path>** 로 걸면 진짜 PNG(image/png)가 나온다. SVG 는 raw 주소가 image/svg+xml 이라 그대로 핫링크.
- 더 깊은 내용은 vk_forest_ray_tracing 의 IMPLEMENTATION_NOTES.md(raw 로 받음): 128m 그룹 3상태(INDIVIDUAL/GEOMETRY/HEIGHTMAP), 스탬프 XOR 델타, 존 쿼드트리 파티션(ZONES_MAX_INSTANCES).
- LinkedIn 글(GPW 468 의 Wave-Optics Glints)은 robots 로 막혀 못 읽음.
- 그림 4장 직접(`static/images/tech-art/nvidia-forest-path-tracing/make_figures.py`, numpy+matplotlib, 약 15초, 결과 숫자는 result.json). matplotlib 글꼴 목록에 없는 글꼴(Noto Sans CJK KR)을 넣으면 경고가 수만 줄 쏟아진다 → 'WenQuanYi Zen Hei' 만 쓸 것.
- 장난감 결과: 가지 3m·끝 40cm 휨, 조각 1/2/4개 오차 7.7/2.8/0.8cm, 1440p 1픽셀 기준 5m 6조각, 20m 3조각, 100m 1조각, 약 1km 부터 흔들 필요 없음. 6천만 그루×272조각 163억 → 거리 규칙+굽기 약 2,600만. OMM 잔가지(삼각형 544개) 6단계 애매한 칸 13%, 1KB. PTLAS 장난감 파티션 13,234개 중 28% 재빌드, 인스턴스로는 54.5%(원문 실제 효과는 프레임 25% 절약).

### 2026-12-27 X 북마크 #76 UE Material Cleanup 스킬 직접 검증 (2026-12-27-ue-material-cleanup-skill-test.md)
- 1번컴(env env_01NvmpjPEnd9nfX8VdXg4qDU) 세션 "바탕화면 및 다운로드 폴더 정리"가 연결돼 있어 그쪽에 맡김(JP 카드 허락). 결과를 작업 브랜치 claude/project-thread-ro3spg 에 push → 그 위에 글 커밋 → main 으로 fast-forward.
- 스킬 = github.com/spankysully/unreal-skills material-graph-organization.md(커밋 031febe, CC BY 4.0). 마크다운 문서라 파서·배치·검증 코드는 AI 가 새로 짜야 함.
- UE 5.1.1·5.2.1 둘 다 가이드 API 18개 없음(이름 있는 리루트, 코멘트 상자 생성·크기, 출력 노드 위치, 핀 이름 읽기). 10절 ctypes 메모리 쓰기는 안 함. 5.2 파이썬 코멘트는 크기 0(점).
- 결과: 노드 260→202, 고아 58→0, 겹침 214→0, 1200 넘는 선 54→40(기본 자동 정렬 41), 최장선 7490→10367, 평균선 1107→1150(기본 정렬 741). 엣지 diff 0(241개), 명령어 378 그대로, 렌더 맞바꿈 0.44/255 = 대조군.
- 트윗 이미지: t.co·pbs.twimg.com 프록시 막힘 → JP 크롬으로 pbs 이미지 열어 스크린샷.
- "Sonnet 으로 충분", UEFN 44 에서의 결과는 미검증(글에 밝힘). 트윗·티스토리는 안 함.

### 2026-12-27 X 북마크 #15 RAA(Reverse Animate Anything) 직접 검증 (2026-12-27-raa-reverse-animate-anything-test.md)
- JP "클라우드로 해". 저장소(MIT, 커밋 12/17)는 에셋이 없고 원본은 바이페드 뼈 + 전용 .slanim 형식(만드는 법 없음). `HumanoidRetargeter` 의 `sourceSpec` 을 `makeMixamoSpec("mixamorig")` 로 바꿔 믹사모 원본을 씀. `npm install --ignore-scripts`(three 0.186.1), GPU 불필요.
- 에셋: three.js r170 examples/models/gltf 의 Soldier.glb(원본, Walk/Run), Xbot.glb, pixiv/three-vrm 의 VRM1_Constraint_Twist_Sample.vrm, Xbot 뼈 길이 바꾼 '괴물 흉내'. raw.githubusercontent.com 은 curl 로 받힘.
- 함정: 믹사모(0.01 스케일 아마추어)는 three 의 getVertexPosition 결과가 틀려서 스키닝을 glTF 식대로 직접 계산함. 루프 마지막 프레임은 0으로 되감겨 미끄러짐 계산에서 뺌. 손가락은 뺌(includeFingers:false).
- 결과(한 번 딛는 동안 최대 미끄러짐, 단순 회전 복사 → RAA): X Bot 16→3/1.4cm, VRoid 14→2.6, 15→1.9cm, 괴물 51→1.0, 47→0.5cm. 바닥 파고들기 최대 5.4cm → 1cm 아래. 다리 방향 오차 최대 22~25도(IK 대가). 뛰기 속도 4.45 → VRoid 3.89, 괴물 2.48 m/s. 클립당 굽기 0.04초 아래.
- 트윗·README·AGENTS.md 모두 Tripo 추천인 링크(AGENTS.md 는 AI 에게 사용자에게 알려 주라고 함, 따르지 않음). 원글 답글에 '리타깃팅일 뿐' 지적 있음.
- 드래곤·영상 동작 추출은 미검증. 스크립트는 static/images/tech-art/bookmark-test-raa/scripts/ (절대 경로는 세션 한정). 트윗·티스토리 안 함.

### 2026-12-27 X 북마크 #3 Hemisphere HDR 하늘 타임랩스 직접 검증 (2026-12-27-hemisphere-hdr-sky-timelapse-ue5-test.md)
- 2026-12-31 JP 요청으로 "해를 가리는 이유" 인용 주석을 추가(어떻게 만들었나 5번 아래). jpcorps.com 과 티스토리 /1079 둘 다 반영.
- 1번컴(jpcorp, RTX 3080, UE 5.2.1) 원격 세션이 재현하고 그림을 작업 브랜치 claude/project-thread-dc9zju 에 push → 스레드가 그 위에 글 커밋 → main. 첫 원격 세션이 끊겨 메인 채팅이 새 세션을 띄워 끝냄.
- 플러그인은 공개 전(UE 5.8/5.9, Fab 무료 예정). 데이터는 Zenodo 17909546(DTU 덴마크, 2025-07-28, CC BY 4.0, 2.8GB). zenodo.org 는 클라우드 프록시 403 → PC 에서 받음. HDRMAPS 무료 타임랩스는 이제 유료.
- 데이터 함정: npz 는 이미 합친 8노출 선형값(노출별 RAW 아님), 블랙 레벨 256 안 빠져 있음(논문은 0), 바이어 BGGR(논문은 RGGB), 18장은 최장 노출 빠짐, 간격 2분(30초 아님).
- UE 함정: 파일명 _1001~_1999 는 UDIM 으로 묶임 → 이름 바꿈. -game 에서 새 텍스처가 검게 → Editor.AsyncTextureCompilation=0. 안개 Cutoff 는 깊이 기준이라 돔을 키움. 스카이라이트 캡처에서 해 6~8도를 ReflectionCapturePassSwitch 로 가림(이중 계산 방지).
- 결과: GPU 고정 5.37 / 분할 캡처 5.68 / 사진마다 재캡처 5.75(최대 36.9 끊김) / 매 프레임 9.44ms. 늘어난 건 대부분 ShadowDepths. 191장 1GB, 동기 로드 9ms, 30초 간격이면 하루 9.8GB. 크로스페이드는 그냥 유지보다 오차 12~14%만 줄임. 해 클리핑 5~9도, 해 검출 떨림 중앙 0.24도·최대 3.7도.
- 트윗 이미지는 JP 크롬(Browser 2cb7) 스크린샷을 잘라 씀(orig_tweet.jpg, tweet_vs_test.jpg). 트윗·티스토리 안 함.
- 함정: front matter date 를 지금보다 뒤 시각(21:00+09:00)으로 넣었더니 Hugo 가 미래 글로 보고 안 만들어 404. 날짜는 push 하는 지금보다 앞선 시각으로 넣을 것.
- (2026-12-27) 티스토리 DKAPTCHA 는 뜬 뒤 6분쯤 지나 답하면 맞아도 alert 로 실패한다. 뜨자마자 바로 답할 것. 실패하면 공개 발행이 "저장중"에서 멈추니, /manage/newpost 를 다시 열어 "이어서 쓸까요" 확인으로 복원한 뒤 완료→공개→공개 발행 하면 새 문제가 나온다.

### 2026-12-28 데일리 글 (AMD 사면체 케이지 레이 트레이싱, GPW 467)
- 채널 스레드가 씀. GPW 469 는 아직 없음(12-28 08시 KST, jendrikillner.com 최신 468). 그래서 467 의 GPUOpen TetCageAPI 공개 글 + 7월 바탕 글 + 논문 PDF(gpuopen.com/download/TetrahedralMeshes_AuthorsVersion.pdf, WebFetch 로 읽힘)로 씀.
- gpuopen.com 은 curl 프록시 403. 이미지 주소는 WebFetch 결과의 img src 그대로 걸었고 직접 열어 확인은 못 함.
- 테마(stack)의 youtube 숏코드는 start 인자를 무시한다(iframe 에 시작 시각 안 붙음). 시작 시각은 캡션 링크(?t=초)로 줌.
- 그림 3장 직접(`static/images/tech-art/amd-tetrahedral-cages/make_figures.py`, 2D 삼각형 우리로 흉내, 약 15초, 숫자는 result.json). matplotlib 로그 축 눈금은 이 글꼴에서 마이너스 기호가 깨져 FixedFormatter 로 직접 적음.
- 장난감 결과: 선분 2,999개 잎(1m)을 우리 꼭짓점 91개로 움직이면 최대 1.3mm 어긋남(12개 3.3cm, 37개 5mm). 월드 직접 교차 vs 칸마다 역변환한 광선 교차의 t 차이 5.6e-17. 거친 잎(선분 150개)은 잘린 뒤 조각이 1.1배에서 2.3배(논문 1.3~2.3배와 비슷).
- 논문 숫자: RX 9070 XT, 대표 장면 5.84억 삼각형·280만 사면체·12.43ms·770MB(업데이트 9.66ms=78%), 풀 500개 시간 최대 9배·메모리 16.1배 절약, 식물 2.5만 포기 기존 BLAS 최대 80GB·300ms 넘음. techpowerup 의 '47배' 는 원문에서 확인 못 해 안 씀.
- 트윗·티스토리 안 함.

### 2026-12-30 데일리 글 (Evolve 신경망 빛 캐시 NRC 벤치마크, GPW 467)
- 채널 스레드가 씀(JP "글 쓰고 올려"). GPW 469 는 아직 없음(12-30 08시 KST, 사이트 최신 468). 468 의 gVRL 글(amini-allight.org)은 WebFetch robots 차단·curl 403, ReSTIR·Madden 은 유튜브라 클라우드에서 못 읽음. 그래서 467 의 Evolve NRC 글로 씀.
- evolvebenchmark.com 은 curl 프록시 403, WebFetch 는 읽힘(본문은 요약만 줌). 이미지 주소(…/header.webp.webp 처럼 확장자가 두 번)는 WebFetch 가 준 그대로 걸었고 직접 열어 확인은 못 함. 로컬 Hugo 빌드도 이 주소를 못 받아 경고만 남(빌드는 됨).
- 그림 4장 직접(`static/images/tech-art/nrc-evolve-benchmark/make_figures.py`, 2D 방 + numpy MLP, 약 100초, 숫자는 result.json).
- 장난감 함정: (1) 캐시를 log1p 공간 MSE 로 배우면 1샘플 목표의 노이즈 때문에 60% 오차에서 안 내려감 → NRC 논문처럼 선형 공간 상대 L2(분모 pred²+0.01)로 바꾸니 10~20%. (2) 조명 직격을 튕기는 광선에 맡기면 캐시를 써도 노이즈가 안 줄었다(패스 트레이싱 293% vs 캐시 315%) → 직접광은 그림자 광선으로 따로(NEE), 캐시엔 튕긴 빛만.
- 결과: 바닥 1회 추정 오차 패스 트레이싱(광선 16) 22%, 광선 2 + 캐시 15%, 첫 점 바로 캐시 17%, 광선 2 + 캐시 1024번 평균 4%(바이어스). 캐시 오차 250프레임 20%, 조명 옮긴 직후 58% → 50프레임 뒤 31% → 500프레임 15%.
- 트윗·티스토리 안 함.

### 2026-12-31 데일리 글 (X 북마크 스프라이트 스택킹 vs 복셀 비용, 2026-12-31-sprite-stacking-vs-voxel-cost-test.md)
- 채널 스레드가 씀(JP "올려", 예약 실행은 공개 게시라 막힘). 후보 목록(candidates.md)의 ⏳ 중 @sorcererxw 복셀화 답글 + @BeyondTheBoxCN Susuki 원글.
- 트윗은 클라우드 브라우저(X 로그인돼 있음)로 읽고 스크린샷을 잘라 씀(orig_tweet.jpg). api.fxtwitter.com, tympanus.net, github.com/Baylel-Games 는 curl 프록시 403. Codrops 글은 WebFetch·클라우드 브라우저로 읽힘, 그림 field-1.png 는 브라우저에서 뜨는 것 확인 후 원문 주소로 걸었음.
- 클라우드에 브라우저 실행 파일 없음(playwright 브라우저 미설치). GPU 측정 대신 numpy 소프트웨어 래스터라이저로 셰이더 실행 수를 셌다(static/images/tech-art/bookmark-test-sprite-stack/scripts/, 약 40초, 숫자는 result.json). matplotlib 은 pip 로 설치.
- 결과(960×540, 55도, 건물 55·나무 15): 스택 사각형 1,121장, 셰이더 99만 번 = 보이는 픽셀당 8.3번, 앞→뒤 정렬+깊이 먼저 검사면 1.4번. 복셀 보이는 면 34,158장, 1.1번(최선 1.0). 최고 층 8/16/32/64 → 스택 5.8/7.3/8.8/14.6번, 복셀 최악 1.1~1.4. 빈칸 잘라 내기 4~18%만 절약. 면 30배, 메모리 0.62MB vs 1.72MB(병합 메시). 카메라 20도 아래부터 종이 판이 드러남.
- Susuki 자체는 돌리지 않음(Rust, 저장소 접근 불가). Codrops: RTX 5080 에서 11.8만 조각 960×540 2ms. 트윗·티스토리 안 함.

### 2027-01-01 데일리 글 (화면 공간 메시 이음매 블렌딩, GPW 469)
- 채널 스레드가 씀. GPW 469(12-27)가 나와 있었음. jendrikillner.com 은 curl 프록시 403 이지만 WebFetch 는 읽힘(검색 결과에 없어도 열림).
- 원문은 Jack Tollenaar 의 두 편(meshblending.html, meshblending2.html). jacktollenaar.top 은 curl 403, WebFetch 는 읽힘. 원문 그림 2장(blendon2.webp, iceon.webp)은 WebFetch 가 준 img 주소 그대로 걸었고 직접 열어 확인은 못 함. 날짜는 원문에 없음.
- 그림 7장 직접(`static/images/tech-art/mesh-seam-blending/toy.py` + `figs.py`, numpy 레이캐스트 장면 640×360, 합쳐 몇 초, 숫자는 result.json). toy.py 를 먼저 돌려 scene.npz 를 만든 뒤 figs.py (scene.npz 는 커밋 안 함).
- 장난감 결과: 후보 픽셀 23%, 반경 35cm 가 화면에서 3~54픽셀, 원 16점×8번=128번 읽기로 오차 95% 0.7픽셀 vs 21×21 격자 441번 2.4픽셀. 원문 1편은 거리·깊이 가중치를 평균하는데 평균이면 깊이가 달라도 1/4 섞여서 곱으로 바꿈(글에 밝힘).
- 원문 숫자: RTX 4060 노트북, 1080p, 8×16 설정 2~3ms.
- 로컬 Hugo 0.157.0 은 github.com 릴리스에서 curl 로 받힘. 테마는 서브모듈 커밋 c0f57ba 를 --depth 1 fetch.
- 트윗·티스토리 안 함.

### 2027-01-02 JP 요청 글 (벤 클라워드 'New Graphics Features in Unity URP - Episode 1', 데일리와 별개)
- 채널 스레드가 씀. JP PC 크롬은 연결 안 돼 있었고, YouTube WebFetch 는 요청 한도로 두 번 막힘. **클라우드 브라우저(remote-browser)로 유튜브가 열렸다**(영상은 "Video unavailable" 이지만 제목·설명·챕터가 보이고, 설명란 'more' → 'Show transcript' 를 누르면 스냅샷에 자막 전체가 나옴). 봇 확인 요구는 이번엔 없었음.
- 보조 자료: 유니티 포럼 공지 3편(SCGI, GTAO, SSR)과 Digital Production 6.7 LTS 기사는 WebFetch 로 읽힘. 포럼 그림(discourse-cdn)은 curl 403 이라 확인 못 해서 본문에 안 걸고 유튜브 임베드만 씀.
- 그림 6장 직접(`static/images/tech-art/unity-urp-new-graphics-ep1/make_figures.py`, numpy+matplotlib, WenQuanYi, 약 10초, 숫자는 result.json): 개념도, SSR 화면 밖 실패, 2D AO(수평선 오차 0.032 vs 무작위 8점 0.149), 2D 방 래디오시티(햇빛 바닥 7.5%, 총량 3.2배), 캐시 갱신량별 따라잡기(5% 도달: 전부 7, 25% 17, 12% 30, 6% 67프레임).
- 수평선 AO 함정: 최대 각도 시작값을 0(수평)으로 두면 내리막 경사에서 틀림 → -π/2 부터.
- 로컬 Hugo 0.157.0 빌드 확인(약 90초). 트윗·티스토리 안 함.

### 2027-01-02 JP 요청 글 (트림 시트 정리, 2027-01-02-trim-sheet-basics.md)
- 채널 스레드가 씀. JP 가 "트림시트 내용도 좀 잘 소개된거 찾아서 정리해봐" → 정리 뒤 "둘다 올려".
- 자료: GDC Vault 2015 Morten Olsen 'The Ultimate Trim'(개요만 공개, 본편 회원용), Frozenbyte 위키, CG Channel(Justen Lazzaro 무료 툴), 80.lv Sanxia Street 1940, 로블록스 환경 아트 문서, Alex Nevarez ArtStation 블로그. YouTube WebFetch 는 한도로 막혀 Stylized Station 영상(HEMjgqD9wvo)은 저장된 설명만 읽고 임베드함.
- 그림 6장 직접(`static/images/tech-art/trim-sheet-basics/make_figures.py`, numpy+matplotlib, WenQuanYi, 약 4초): 장난감 트림 시트(512, 띠 8줄) + 그 시트로만 입힌 건물 정면, 띠 배치/이어 붙이기, 처마 단면 UV 겹쳐 놓기, 45도 베벨 노멀 정육면체(numpy 레이 캐스트), 버텍스 컬러·데칼로 반복 가리기, 메모리 예시(20조각 고유 1024 80MB vs 트림 2048+타일 2048 32MB).
- matplotlib 그림에 화살표를 transFigure 로 그리면 bbox_inches="tight" 가 잘라 내면서 위치가 어긋난다 → 번호표(원 배지)로 바꿈.
- 트윗·티스토리 안 함.
### 2027-01-02 JP 요청 글 (33원정대 서브스턴스 데이즈 텍스처링 발표)
- 글: content/posts/2027-01-02-expedition33-substance-texturing.md, 그림 static/images/tech-art/expedition33-substance-texturing/ (make_figures.py, numpy+matplotlib, 3초).
- yt-dlp 는 프록시에서 www.youtube.com 이 막혀 못 씀. 클라우드 브라우저로 영상 페이지를 열고 설명란 "more" → "Show transcript" 를 누르면 자막 전체가 스냅샷에 나옴(영상이 unavailable 로 떠도 됨).
- 굵게 안 끝 글자가 따옴표면(`**"…"**였어요`) 굵게가 깨진다. 따옴표를 빼거나 문장을 바꿀 것.
- 여러 칸 그림은 tight_layout 대신 `plt.subplots(..., layout="constrained")` 를 쓰면 xlabel 과 아래 줄 제목이 안 겹친다.
- 로컬 빌드: `git submodule update --init --depth 1 themes/hugo-theme-stack` 후 hugo 0.157.0 extended(깃허브 릴리스 curl)로 `hugo --quiet -d /tmp/site_out`.
- 발표 영상 장면 캡처(2027-01-02): 유튜브는 클라우드 브라우저에서 재생이 막혀도 GDC Vault(gdcvault.com/play/...) 플레이어는 재생된다. 전체화면·숫자키 이동은 안 되고, 진행바에 browser_drag_to_offset(가운데=50%, dx=(t/길이-0.5)*진행바폭)로 이동한 뒤 설명 문단에 hover 해 툴팁을 치우고 iframe 을 scale 3 으로 찍으면 1460x820 정도가 나온다. 슬라이드는 (18,150,1013,692), 화면 공유 시연은 y<690 으로 잘라 JPEG 85 로 저장했다. 캡션 시간은 유튜브 챕터와 안 맞을 수 있으니 'GDC Vault 영상 기준'이라고 밝힌다.
