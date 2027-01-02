---
title: "33원정대는 텍스처를 어떻게 칠했나: 서브스턴스 데이즈 발표 정리"
date: 2027-01-02T22:30:00+09:00
draft: false
categories: ["테크니컬 아트"]
tags: ["클레르 옵스퀴르", "33원정대", "서브스턴스 페인터", "서브스턴스 디자이너", "스마트 머티리얼", "텍스처링"]
source_url: "https://www.youtube.com/watch?v=XLI_bVi4WPc"
source_title: "Four Artists Use Substance 3D to Texture Clair Obscur: Expedition 33"
source_author: "Alan Reynaud, Mathieu Costat (Sandfall Interactive), Adobe Substance 3D"
summary: "GDC 2026 서브스턴스 데이즈에서 샌드폴 인터랙티브 아티스트 두 명이 '클레르 옵스퀴르: 33원정대'를 어떻게 텍스처링했는지 발표했습니다. 전담 머티리얼 아티스트 없이 에셋 천 개를 칠한 비결인 스마트 머티리얼 창고, 'Base' 레이어, UV 셸 선택, 큰 건물용 마스크 워크플로, 스타일라이즈 필터를 그림과 함께 정리합니다."
image: "/images/tech-art/expedition33-substance-texturing/fig1_concept.png"
---

2025년에 상을 휩쓴 '클레르 옵스퀴르: 33원정대'(Clair Obscur: Expedition 33) 다들 아시지요.
보면서 제일 궁금했던 게 이거였습니다.
"이 인원으로 이 때깔을 어떻게 뽑았지?"

마침 GDC 2026의 서브스턴스 데이즈(Substance Days)에서 샌드폴 인터랙티브(Sandfall Interactive) 아티스트들이 텍스처링 얘기를 직접 풀었고, 어도비가 영상을 올려 줬습니다.
발표자는 리드 캐릭터 아티스트 알랑 레이노(Alan Reynaud)와 배경 아티스트 마티외 코스타(Mathieu Costat)입니다.
제목은 "아티스트 넷"인데 무대에는 두 분만 나왔어요.

{{< youtube XLI_bVi4WPc >}}
*GDC 2026 서브스턴스 데이즈의 33원정대 텍스처링 발표입니다. 55분 정도이고, 중간에 서브스턴스 페인터 시연이 길게 들어 있습니다. (출처: [Adobe Substance 3D, YouTube](https://www.youtube.com/watch?v=XLI_bVi4WPc))*

본문 중간의 장면 사진은 GDC Vault에 올라온 같은 발표 영상에서 캡처했습니다. 사진 아래 시간은 GDC Vault 영상 기준입니다.

## 먼저 한 장으로 보기

![33원정대 텍스처링 개념도](/images/tech-art/expedition33-substance-texturing/fig1_concept.png)
*발표 내용을 한 장으로 그렸습니다. 적은 인원이 스마트 머티리얼 창고를 만들어 캐릭터와 배경이 같이 쓰고, 그 밑을 네 가지 요령이 받쳐 주는 구조입니다.*

먼저 숫자부터 보면 이렇습니다.

- **팀**: 2020년 몽펠리에에서 시작했고, 핵심 인원은 40명 정도라고 합니다. 레벨 디자이너가 한 명, 테크니컬 아티스트도 한 명이었대요.
- **배경**: 텍스처를 입힌 에셋이 약 1,000개, 메인 레벨 19개에 선택 레벨이 수십 개입니다.
- **캐릭터**: 약 120명입니다. 주인공 10명, 스킨 25개쯤, 적 60개쯤, NPC 20명쯤이에요.

전담 머티리얼 아티스트는 없었습니다.
그러니 "하나 만들어서 여러 번 쓴다"가 모든 기법의 바탕에 깔려 있어요.

## 미술 방향: 대비가 곧 정체성

배경은 19세기 말 프랑스의 벨 에포크에 아르데코를 섞은 세계입니다.
게임 제목의 '클레르 옵스퀴르'가 명암을 강하게 대비시키는 회화 기법이잖아요.
그래서 빛만이 아니라 **형태, 재질, 색까지 전부 대비를 세게** 주는 게 원칙이었다고 합니다.
배경은 "살아 있는 그림"을 목표로 컨셉 아트의 분위기를 엔진에서 그대로 살리려 했고요. ([4:02](https://www.youtube.com/watch?v=XLI_bVi4WPc&t=242))

![미술 방향 슬라이드](/images/tech-art/expedition33-substance-texturing/cap01_art_direction.jpg)
*GDC Vault 발표 영상 7:05 장면입니다. 미술 방향 슬라이드로, 현실적인 건축에 상상 속 요소를 섞고 분위기를 중시하며 살아 있는 그림 같은 배경을 목표로 한다고 적혀 있습니다. 아래 두 장의 컨셉 아트에서 강한 색 대비가 보입니다. (출처: 알랑 레이노·마티외 코스타, "Four Artists Use Substance 3D to Texture Clair Obscur: Expedition 33", [GDC Vault](https://gdcvault.com/play/1036061/Four-Artists-Use-Substance-3D))*

## 스마트 머티리얼은 만들면서 쌓는다

흥미로웠던 건 스마트 머티리얼을 처음부터 잔뜩 만들어 두지 않았다는 점입니다.
제작하다가 잘 나온 소품이 생기면 그걸 스마트 머티리얼로 떠 둡니다.
예를 들어 뤼미에르 레벨의 소품에서 나온 흑금 메탈이 다른 레벨로, 캐릭터 팀으로 넘어갑니다. ([8:57](https://www.youtube.com/watch?v=XLI_bVi4WPc&t=537))
캐릭터와 배경이 같은 재질을 쓰니 둘이 한 세계처럼 붙어 보이는 효과도 덤으로 생겼다고 해요.

![흑금 재질 예시 슬라이드](/images/tech-art/expedition33-substance-texturing/cap02_black_gold.jpg)
*GDC Vault 발표 영상 11:30 장면입니다. 흑금(Black and Gold) 스마트 머티리얼을 입힌 소품들입니다. 창틀, 액자, 의자, 피아노, 조각상, 꽃병, 샹들리에가 모두 같은 재질 하나로 칠해져 있어 한 세계의 물건처럼 보입니다. (출처: 알랑 레이노·마티외 코스타, "Four Artists Use Substance 3D to Texture Clair Obscur: Expedition 33", [GDC Vault](https://gdcvault.com/play/1036061/Four-Artists-Use-Substance-3D))*

## 'Base' 레이어: 형태부터 잡고 재질은 나중에

시연의 핵심은 알랑이 갑옷을 칠할 때 제일 먼저 끌어다 놓는 'Base'라는 스마트 머티리얼이었습니다. ([18:51](https://www.youtube.com/watch?v=XLI_bVi4WPc&t=1131))
레이어 여섯 장짜리인데, 순서를 장난감으로 흉내 내 보면 이렇습니다.

![Base 레이어 단계별 흉내](/images/tech-art/expedition33-substance-texturing/fig2_base_stack.png)
*numpy로 만든 갑옷 판에 발표의 레이어 순서를 그대로 쌓아 봤습니다. 회색 한 장에서 시작해 AO, 커버처, 캐비티, 빛을 차례로 얹으면 재질 없이도 형태가 또렷하게 보입니다. 실제 페인터 결과가 아니라 순서를 보여 주는 장난감입니다.*

1. **회색 바탕**에 러프니스를 1로 둡니다. 반사를 없애서 형태만 보려는 거예요.
2. 구운 **AO 맵**에 레벨을 걸어 곱하기로 얹습니다.
3. 구운 **커버처 맵**으로 튀어나온 모서리를 밝힙니다.
4. 커버처를 복사해서 **뒤집으면 캐비티**가 됩니다. 오목한 곳을 한 번 더 누릅니다.
5. **라이트 제너레이터**로 위에서 빛을 받은 느낌을 줍니다.
6. 그 위에 흑요석, 금 같은 **스마트 머티리얼**을 끌어다 놓습니다.

여기서 말하는 '대비'의 정체가 이겁니다.
모서리는 밝게, 틈은 어둡게, 금속성과 러프니스도 세게 갈라서 반사가 확 살게 합니다. ([12:39](https://www.youtube.com/watch?v=XLI_bVi4WPc&t=759))

굽기 오류가 보여도 안 보이는 곳이면 그냥 둡니다. 알랑 표현으로는 "싸울 곳을 골라라"였어요.

![페인터의 Base 레이어 스택](/images/tech-art/expedition33-substance-texturing/cap05_painter_base_layers.jpg)
*GDC Vault 발표 영상 20:30 장면입니다. 알랑이 갑옷에 Base를 깔아 둔 상태입니다. 오른쪽 레이어 창에 Curvature Invert, Curvature, AO, Light, Shadows 레이어가 차례로 쌓여 있고, 아직 재질을 얹지 않았는데도 주름과 모서리가 또렷하게 보입니다. (출처: 알랑 레이노·마티외 코스타, "Four Artists Use Substance 3D to Texture Clair Obscur: Expedition 33", [GDC Vault](https://gdcvault.com/play/1036061/Four-Artists-Use-Substance-3D))*

![금 레이어 마스크](/images/tech-art/expedition33-substance-texturing/cap06_painter_gold_mask.jpg)
*GDC Vault 발표 영상 25:07 장면입니다. Base 위에 금 레이어(Gold_Expedition)를 얹으면서 마스크만 띄워 본 장면입니다. 검은 부분이 금이 들어갈 곳이고, 체크무늬 부분은 가려지는 곳입니다. 오른쪽 아래에는 커버처를 더하기(Linear Dodge)로 섞는 설정이 보입니다. (출처: 알랑 레이노·마티외 코스타, "Four Artists Use Substance 3D to Texture Clair Obscur: Expedition 33", [GDC Vault](https://gdcvault.com/play/1036061/Four-Artists-Use-Substance-3D))*
이렇게 해서 갑옷 한 벌에 실제 제작에서는 1시간쯤 걸렸다고 합니다.

## 반듯한 마스크는 가짜 티가 난다

마티외는 배경 쪽에서 같은 원리를 씁니다.
다만 스마트 마스크를 그대로 쓰면 가장자리가 너무 반듯해서 컴퓨터가 만든 티가 난대요.
그래서 워프(warp) 노드로 가장자리를 흔들고, 한 겹을 더 얹어 넓고 밋밋한 면을 깨 줍니다.

![커버처와 AO 슬라이드](/images/tech-art/expedition33-substance-texturing/cap03_curv_ao_slide.jpg)
*GDC Vault 발표 영상 13:25 장면입니다. 배경 팀은 모든 에셋에 커버처와 AO를 더한다고 합니다. 노이즈를 넣거나 뺀 제너레이터, 구운 맵 직접 쓰기, 스마트 마스크 세 가지 방법을 쓴다고 적혀 있습니다. (출처: 알랑 레이노·마티외 코스타, "Four Artists Use Substance 3D to Texture Clair Obscur: Expedition 33", [GDC Vault](https://gdcvault.com/play/1036061/Four-Artists-Use-Substance-3D))*

![커버처와 AO를 얹은 건물](/images/tech-art/expedition33-substance-texturing/cap04_curv_ao_building.jpg)
*GDC Vault 발표 영상 14:57 장면입니다. 왼쪽이 커버처 마스크이고 오른쪽이 Base에 AO 마스크를 얹은 결과입니다. 조각 장식의 모서리가 밝게, 틈이 어둡게 잡혀 형태가 잘 읽힙니다. 왼쪽 위 레이어 창에 워프(warp)와 레벨(Levels)을 건 커버처 레이어가 보입니다. (출처: 알랑 레이노·마티외 코스타, "Four Artists Use Substance 3D to Texture Clair Obscur: Expedition 33", [GDC Vault](https://gdcvault.com/play/1036061/Four-Artists-Use-Substance-3D))*

![마스크 가장자리 깨기](/images/tech-art/expedition33-substance-texturing/fig3_mask_breakup.png)
*돌 네 덩어리의 AO와 커버처 마스크입니다. 그대로 쓰면 선이 자로 그은 듯 보이고, 워프로 흔들고 얕은 층을 하나 더 얹으면 손으로 칠한 것처럼 불규칙해 보입니다.*

스캔한 나무 둥치가 너무 밋밋했을 때도 흙 마스크, AO 스마트 마스크에 워프, 커버처 스마트 마스크에 워프를 차례로 얹어서 살렸다고 합니다.

## UV는 옷 재봉선처럼 자른다

캐릭터는 지브러시 하이폴리, 블렌더 로우폴리, 서브스턴스 페인터 순서로 만듭니다. ([15:57](https://www.youtube.com/watch?v=XLI_bVi4WPc&t=957))
알랑이 반복해서 강조한 건 **다음 단계를 생각하라**는 말이었어요.

- UV 이음매는 실제 옷의 재봉선 자리에 둡니다.
- UV 셸을 곧게 펴서 천 무늬 노이즈가 올바른 방향으로 흐르게 합니다.
- 재질을 나눌 곳은 클릭 한 번에 선택되게 UV를 나눠 둡니다.

![블렌더에서 본 셔츠 UV 이음매](/images/tech-art/expedition33-substance-texturing/cap07_blender_uv_seams.jpg)
*GDC Vault 발표 영상 17:49 장면입니다. 블렌더에서 셔츠를 고른 모습입니다. 빨간 선이 UV 이음매인데, 실제 셔츠의 재봉선 자리를 따라 잘려 있는 게 보입니다. (출처: 알랑 레이노·마티외 코스타, "Four Artists Use Substance 3D to Texture Clair Obscur: Expedition 33", [GDC Vault](https://gdcvault.com/play/1036061/Four-Artists-Use-Substance-3D))*

![페인터에서 셔츠 무늬 확인](/images/tech-art/expedition33-substance-texturing/cap08_painter_shirt_pattern.jpg)
*GDC Vault 발표 영상 27:48 장면입니다. 페인터에서 와이어프레임과 체크 무늬를 띄워 본 장면입니다. UV 셸을 곧게 펴 두어서 바지의 체크 칸이 찌그러지지 않고 고르게 흐르는 게 보입니다. (출처: 알랑 레이노·마티외 코스타, "Four Artists Use Substance 3D to Texture Clair Obscur: Expedition 33", [GDC Vault](https://gdcvault.com/play/1036061/Four-Artists-Use-Substance-3D))*

그러면 페인터에서 손으로 마스크를 칠하는 대신 **UV 셸 선택**으로 영역을 고를 수 있습니다.
재사용도 철저합니다. 구스타브 정장 재질을 색만 바꿔 셔츠에 쓰고, 르누아르의 부츠 가죽을 다른 캐릭터에 쓰는 식이에요.
적도 다른 적의 팔, 막대사탕 같은 부품을 가져와 모델링과 텍스처를 같이 재사용했다고 합니다.

![적 캐릭터에 Base와 재질을 얹은 모습](/images/tech-art/expedition33-substance-texturing/cap09_enemy_base.jpg)
*GDC Vault 발표 영상 30:06 장면입니다. 적 캐릭터를 칠하는 장면입니다. 레이어는 BASE 위에 재질 폴더(FINALGESTRAL), 어둡게 할 곳, 흰 모서리 레이어 몇 장뿐입니다. 스마트 머티리얼을 가져다 쓰니 레이어가 이만큼 짧게 끝나는 게 보입니다. (출처: 알랑 레이노·마티외 코스타, "Four Artists Use Substance 3D to Texture Clair Obscur: Expedition 33", [GDC Vault](https://gdcvault.com/play/1036061/Four-Artists-Use-Substance-3D))*

## 큰 건물은 마스크 워크플로

배경 에셋 중 크고 자주 쓰는 건물은 방식이 다릅니다. ([33:54](https://www.youtube.com/watch?v=XLI_bVi4WPc&t=2034))
텍스처를 통째로 굽지 않고, 엔진에서 바꿔 끼울 수 있는 타일링 바탕 텍스처 위에 마스크를 얹습니다.

![마스크 워크플로 흉내](/images/tech-art/expedition33-substance-texturing/fig4_mask_workflow.png)
*기둥 하나로 마스크 워크플로를 흉내 냈습니다. 타일 텍스처에 커버처와 AO를 곱하고, RGB 마스크 한 장에 덧칠, 금, 흘러내린 페인트를 담습니다. 아래 줄처럼 바탕과 색만 바꾸면 같은 기둥이 다른 레벨에서 전혀 다른 물건으로 보입니다.*

- 지브러시 메시의 노멀을 페인터에서 굽습니다.
- 커버처와 AO 마스크, 그리고 페인터에서 만든 추가 레이어 최대 4개(RGB 마스크)를 뽑습니다.
- 엔진의 마스터 머티리얼이 이걸 받아 페인트 색, 금, 흐르는 페인트 효과를 입힙니다.

![배의 마스크 설정](/images/tech-art/expedition33-substance-texturing/cap12_masks_setup_boat.jpg)
*GDC Vault 발표 영상 37:46 장면입니다. 원정대 배의 마스크 설정 슬라이드입니다. 아래가 칠한 결과이고, 위는 마스크를 색으로 띄운 모습입니다. 판자마다 얼룩 위치가 달라서 큰 배인데도 같은 무늬가 반복돼 보이지 않습니다. (출처: 알랑 레이노·마티외 코스타, "Four Artists Use Substance 3D to Texture Clair Obscur: Expedition 33", [GDC Vault](https://gdcvault.com/play/1036061/Four-Artists-Use-Substance-3D))*

실제로 한 레벨의 기둥을 크림슨 숲에서 바탕 텍스처와 파라미터만 바꿔 다시 썼다고 해요.
원정대 배 바닥의 물 자국과 녹도 이 방식이었습니다.
이 워크플로는 80.lv 블로그 글에서 배웠다고 하더라고요.

텍스처 출력도 아낍니다. 일반 에셋은 맵 두 장이고, 노멀은 R과 G만 저장한 뒤 B는 셰이더에서 다시 계산합니다. ([39:20](https://www.youtube.com/watch?v=XLI_bVi4WPc&t=2360))
배경 텍스처는 전부 2K입니다.

![텍스처 패킹 설정](/images/tech-art/expedition33-substance-texturing/cap13_texture_packing.jpg)
*GDC Vault 발표 영상 40:04 장면입니다. 페인터의 출력 설정 화면입니다. 프리셋 이름(NCAO)으로 보아 노멀, 커버처, AO를 텍스처 한 장의 채널에 나눠 담는 설정으로 보입니다. (출처: 알랑 레이노·마티외 코스타, "Four Artists Use Substance 3D to Texture Clair Obscur: Expedition 33", [GDC Vault](https://gdcvault.com/play/1036061/Four-Artists-Use-Substance-3D))*

## 스타일라이즈 필터가 살려 준 DLC

DLC 레벨 중에 아이가 상상한 듯한 2D 느낌의 레벨이 있었다고 합니다.
처음에는 거친 붓으로 빛과 그림자를 손으로 칠했는데, 때마침 페인터 업데이트에 들어온 **스타일라이즈 필터**가 "우리를 살렸다"고 해요.
필터 한 번으로 그림처럼 바뀌고, 노멀 맵에도 복사해 그림자를 더 또렷하게 했답니다.
게임 속 액자 그림도 인게임 스크린숏에 유화 필터를 걸어 만들었대요.

![페인터 스타일라이즈 레이어](/images/tech-art/expedition33-substance-texturing/cap10_enemy_stylization.jpg)
*GDC Vault 발표 영상 32:35 장면입니다. DLC 적 캐릭터에 스타일라이즈 필터를 건 장면입니다. 레이어 창에 색용 Stylization과 노멀용 Stylization Normals가 따로 있어서, 색과 그림자를 같이 그림처럼 바꾼다는 게 보입니다. (출처: 알랑 레이노·마티외 코스타, "Four Artists Use Substance 3D to Texture Clair Obscur: Expedition 33", [GDC Vault](https://gdcvault.com/play/1036061/Four-Artists-Use-Substance-3D))*

![스타일라이즈 예시 슬라이드](/images/tech-art/expedition33-substance-texturing/cap11_stylisation_slide.jpg)
*GDC Vault 발표 영상 35:05 장면입니다. 같은 풍선을 비교한 슬라이드입니다. 왼쪽은 원본, 가운데는 유화 효과(MatFX oil painting), 오른쪽은 거기에 스타일라이즈를 더한 것으로, 오른쪽으로 갈수록 붓자국이 굵게 뭉쳐 보입니다. (출처: 알랑 레이노·마티외 코스타, "Four Artists Use Substance 3D to Texture Clair Obscur: Expedition 33", [GDC Vault](https://gdcvault.com/play/1036061/Four-Artists-Use-Substance-3D))*

![스타일라이즈 원리 흉내](/images/tech-art/expedition33-substance-texturing/fig5_stylize.png)
*페인터 필터 자체는 아니고, 비슷한 원리의 쿠와하라 필터로 흉내 낸 그림입니다. 필터를 두 번 걸자 잔무늬 양이 원본의 약 35퍼센트로 줄고, 잔노이즈가 붓으로 뭉갠 듯한 덩어리로 바뀐 게 보입니다.*

## 질의응답에서 건진 것

([43:57](https://www.youtube.com/watch?v=XLI_bVi4WPc&t=2637))

- 전담 머티리얼 아티스트는 없어도 됐다고 합니다. 타일 텍스처는 마켓 에셋을 고치거나, 페인터에서 한 조각을 잘라 타일로 만들거나, 꼭 필요할 때만 서브스턴스 디자이너로 만들었어요.
- 디자이너로 만든 건 붓자국 노이즈, 엔진에서 파라미터로 그림을 바꾸는 깃발 텍스처, 뤼미에르 건물 전체에 월드 좌표로 투영하는 때 마스크 같은 것들입니다.
- 색 변형은 색조 파라미터와 곱하기로, 밝기·채도·대비는 엔진에서 조정했습니다.
- 굽기는 메시 이름 끝의 _high, _low로 짝을 맞춥니다.
- 엔진 마스터 머티리얼은 마스크 워크플로용 하나, 일반 배경 에셋용 하나에 특수 효과용 머티리얼 함수를 붙이는 구조였대요.

## 생각해 볼 만한 것

**"먼저 창고를 만든다"가 아니라 "만들면서 창고가 찬다".**
작은 팀이 라이브러리부터 설계하면 쓰지도 않을 재질을 만들다 시간이 다 갑니다.
잘 나온 결과물을 그때그때 떠 두는 쪽이 훨씬 현실적으로 보여요.
대신 이름 붙이기와 노출할 파라미터 고르기는 신경 써야 합니다. 알랑도 중요한 레이어만 이름을 바꿔 둔다고 했고요.

**형태가 먼저고 재질은 나중.**
'Base'가 하는 일은 결국 회색 점토 렌더를 텍스처 안에 구워 두는 겁니다.
이렇게 하면 어떤 재질을 얹어도 형태가 먼저 읽히니, 스타일이 센 게임에서 특히 잘 먹힐 것 같습니다.

**툴 업데이트를 챙겨 보는 것도 실력.**
DLC를 살린 필터 얘기에서 발표자들이 "업데이트에 호기심을 가져라"라고 한 게 기억에 남습니다.
손으로 며칠 칠할 일을 버튼 하나로 줄여 주는 기능이 생각보다 자주 나오거든요.

## 더 보기

- 원본 영상: [Four Artists Use Substance 3D to Texture Clair Obscur: Expedition 33 (Adobe Substance 3D)](https://www.youtube.com/watch?v=XLI_bVi4WPc)
- GDC Vault: [Four Artists Use Substance 3D to Texture Clair Obscur: Expedition 33](https://gdcvault.com/play/1036061/Four-Artists-Use-Substance-3D)
- 어도비 블로그 인터뷰: [How Substance 3D powered the art of Clair Obscur: Expedition 33](https://blog.adobe.com/en/publish/2025/10/16/how-substance-3d-powered-art-clair-obscur-expedition-33)
- 이 글의 그림을 만든 스크립트: [make_figures.py](/images/tech-art/expedition33-substance-texturing/make_figures.py)
