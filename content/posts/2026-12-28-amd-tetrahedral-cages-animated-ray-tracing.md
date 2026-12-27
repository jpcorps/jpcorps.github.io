---
title: "삼각형은 그대로 두고 '우리'만 흔든다, AMD 사면체 케이지로 움직이는 물체 레이 트레이싱하기"
date: 2026-12-28T07:30:00+09:00
draft: false
categories: ["테크니컬 아트"]
tags: ["레이 트레이싱", "애니메이션", "식생", "BVH", "최적화"]
source_url: "https://gpuopen.com/learn/amd-worldmotion-tetcageapi/"
source_title: "Building and rendering tetrahedral cages for animated geometry"
source_author: "Alexander Blake-Davies, Holger Gruen (AMD)"
summary: "레이 트레이싱은 따로따로 움직이는 물체가 많으면 메모리와 시간이 폭발합니다. AMD 는 물체를 성긴 삼각뿔 '우리'에 넣고, 삼각형 대신 우리만 움직이는 방법으로 애니메이션 삼각형 5억 8천만 개를 60fps 로 레이 트레이싱했습니다. 이번에 코드까지 공개된 이 방법을 2D 장난감으로 직접 만들어 보며 풀어 봅니다."
image: "https://gpuopen.com/images/rt_massive_teaser_gamma.pHbjPA7t.jpg"
---

> 원문: [Building and rendering tetrahedral cages for animated geometry](https://gpuopen.com/learn/amd-worldmotion-tetcageapi/) — Alexander Blake-Davies, Holger Gruen, AMD GPUOpen (2026년 12월 9일)
>
> 바탕 글과 논문: [Ray tracing massive amounts of animated geometry using tetrahedral cages](https://gpuopen.com/learn/ray-tracing-massive-amounts-animated-geometry/) (Holger Gruen, 2026년 7월), 논문 [Ray Tracing Massive Amounts of Animated Geometry](https://gpuopen.com/download/TetrahedralMeshes_AuthorsVersion.pdf) (Gruen, Benthin, Kern, McAllister, High-Performance Graphics 2026)

## 어제는 엔비디아 숲, 오늘은 AMD 풀밭

어제 [엔비디아 숲 데모 글]({{< relref "2026-12-27-nvidia-forest-path-tracing.md" >}})에서 레이 트레이싱이 바람에 흔들리는 나무에 유난히 약하다는 얘기를 했지요.
그 글을 쓰고 나서 Graphics Programming Weekly 를 한 호 거슬러 올라가 보니, AMD 도 같은 문제를 전혀 다른 방향에서 풀고 있더군요.

엔비디아가 "화면에서 안 보이는 만큼 줄이고, 바뀐 곳만 다시 짓자"였다면, AMD 는 이렇게 말합니다.
**"삼각형은 아예 안 움직이면 되잖아?"**

물체를 성긴 삼각뿔 그물, 그러니까 '우리(cage)'에 넣어 두고, 매 프레임 그 우리만 움직인다는 겁니다.
이 아이디어로 쓴 논문이 올해 HPG(High-Performance Graphics) 학회에서 최우수 논문상 3위를 받았고, 이번 12월에 연구용 코드가 통째로 공개됐습니다.
오늘은 코드 공개 글을 중심으로, 바탕 논문까지 같이 읽어 보겠습니다.

![애니메이션 삼각형 약 5억 8천만 개를 60fps 로 레이 트레이싱한 장면](https://gpuopen.com/images/rt_massive_teaser_gamma.pHbjPA7t.jpg)
*삼각형 약 5억 8,500만 개가 전부 움직이는 장면을 Radeon RX 9070 XT, 1080p 에서 60fps 로 레이 트레이싱했답니다. (출처: [원문](https://gpuopen.com/learn/ray-tracing-massive-amounts-animated-geometry/))*

HPG 발표 생중계 영상도 있습니다. 1시간 0분 31초쯤부터가 이 논문 차례입니다.

{{< youtube h2V8YyfKCVs >}}
*HPG 2026 발표 생중계. [이 논문 부분부터 바로 보기](https://www.youtube.com/live/h2V8YyfKCVs?t=3631s) (출처: High-Performance Graphics)*

## 먼저, 레이 트레이싱이 움직이는 물체를 싫어하는 이유

복습 삼아 짧게만 짚고 가지요.

레이 트레이싱은 광선을 쏘기 전에 세상 전체를 '가속 구조'로 정리해 둡니다.
상자 안에 상자를 넣는 식으로 삼각형을 묶어 두는 건데, 이걸 BVH(바운딩 볼륨 계층)라고 부릅니다.
물체 하나의 삼각형을 정리한 아래층을 BLAS, "어느 물체를 어디에 놓았나"를 적은 위층을 TLAS 라고 하고요.

물체가 딱딱하게 돌거나 옮겨지기만 하면 쉽습니다.
TLAS 에 적힌 위치와 방향, 즉 '인스턴스 변환'만 바꾸면 되니까요.

문제는 **휘는** 물체입니다.
풀 한 포기가 휘면 삼각형 하나하나의 위치가 다 바뀌니까 BLAS 를 매 프레임 고쳐야 합니다.
그리고 풀 만 포기가 다 다르게 휘면? BLAS 도 만 개를 따로 둬야 하지요.

논문에 숫자가 나옵니다.
식물 2만 5천 포기를 보통 방식으로 하면 BLAS 에 GPU 메모리가 최대 80GB 들고, 고치는 데만 300ms 넘게 걸린답니다.
1초에 3장도 못 그리는 셈이지요.

## 우리만 움직이고, 광선을 '되돌려' 보낸다

AMD 의 방법은 순서로 보면 이렇습니다.

1. 미리 할 일: 물체를 격자로 감싸고, 칸마다 삼각뿔(사면체) 6개로 쪼갭니다. 물체가 안 걸친 칸은 버립니다. 이게 '우리'입니다.
2. 물체의 삼각형을 이 삼각뿔 경계로 잘라서, 삼각뿔마다 작은 조각(μMesh)을 만듭니다.
3. 조각마다 작은 BLAS 를 **딱 한 번** 짓고 다시는 안 건드립니다.
4. 매 프레임 할 일: 우리의 꼭짓점만 움직입니다. 그리고 삼각뿔마다 "쉬는 자세의 삼각뿔을 지금 모양으로 옮기는 변환"을 구해서 TLAS 의 인스턴스로 넣습니다.

![원문의 전체 흐름 그림](https://gpuopen.com/images/rt_massive_workflow_v3.uOv7toTw.jpg)
*전체 흐름. 미리 우리를 만들고 조각을 잘라 작은 BLAS 를 지어 두면, 실행 중에는 우리만 움직입니다. (출처: [원문](https://gpuopen.com/learn/ray-tracing-massive-amounts-animated-geometry/))*

여기서 핵심은 4번의 그 '변환'입니다.
삼각뿔은 꼭짓점이 4개라서, 쉬는 자세의 꼭짓점 4개와 움직인 꼭짓점 4개만 알면 둘을 잇는 **아핀 변환**이 딱 하나로 정해집니다.
아핀 변환은 늘이고, 기울이고, 돌리고, 옮기는 것까지 하는 변환인데, 곧은 선은 곧은 선으로 보낸다는 성질이 있지요.

마침 레이 트레이싱 하드웨어는 원래 인스턴스마다 이런 변환을 받습니다.
광선이 인스턴스에 들어가면, 하드웨어가 변환의 역을 광선에 곱해서 물체의 원래 공간으로 보낸 다음 거기서 삼각형과 맞혀 보거든요.
AMD 는 이걸 그대로 씁니다.
삼각뿔 하나를 인스턴스 하나로 두면, **광선이 알아서 쉬는 자세로 되돌아가서** 안 움직인 조각과 맞혀 봅니다.

말로만 하면 감이 잘 안 오실 것 같아서, 제가 3D 를 2D 로 줄여서 직접 만들어 봤습니다.
삼각뿔 대신 삼각형 우리, 삼각형 메시 대신 촘촘한 지그재그 잎 한 장입니다.

![2D 장난감: 쉬는 자세의 잎과 우리, 우리만 움직인 결과, 정답과 비교](/images/tech-art/amd-tetrahedral-cages/cage_deform.png)
*제가 만든 2D 장난감. 선분 2,999개짜리 잎(높이 1m)을 삼각형 124개짜리 우리로 감쌌습니다. 우리 꼭짓점 91개만 휘게 했는데, 모든 점을 직접 휘게 한 정답(빨간 선)과 거의 구분이 안 됩니다. 이때 가장 많이 어긋난 곳이 1.3mm 입니다.*

매 프레임 움직이는 점이 3,000개에서 91개가 됐습니다.
3D 에서 이 차이는 훨씬 더 커지겠지요. 삼각형이 몇만 개든 우리는 성기게 둘 수 있으니까요.

다음은 광선입니다.
월드에서 곧게 쏜 광선을, 지나가는 삼각형 칸마다 그 칸의 역변환으로 쉬는 자세 공간에 되돌려 보내 봤습니다.

![월드의 곧은 광선이 쉬는 자세 공간에서는 칸마다 꺾인 선이 된다](/images/tech-art/amd-tetrahedral-cages/ray_rest_space.png)
*같은 색 칸끼리 짝입니다. 월드에서는 곧은 광선(왼쪽)이 쉬는 자세 공간(오른쪽)에서는 칸마다 방향이 달라져 꺾인 선이 됩니다. 그래도 맞은 점은 같고, 두 방법으로 구한 맞은 거리 t 는 차이가 0.00000000000000006 정도였습니다.*

재밌는 점은 광선 방향을 다시 정규화하지 않는다는 겁니다.
변환을 원점과 방향에 그냥 곱하면 광선 위의 '몇 번째 지점인가'를 나타내는 t 값이 그대로 유지됩니다.
그래서 칸마다 따로 맞혀 봐도 가장 가까운 것을 그냥 비교하면 되지요.
생각보다 별거 없지요?

## 그럼 빈틈은 없나

물론 공짜는 아닙니다. 논문이 솔직하게 적어 둔 대가가 몇 가지 있습니다.

**첫째, 움직임이 '조각조각 곧은' 근사입니다.**
삼각뿔 하나 안에서는 늘이고 기울이는 것밖에 못 하니까, 삼각뿔보다 작은 주름이나 관절에서 확 꺾이는 움직임은 못 따라갑니다.
논문은 관절 근처에 이런 티가 난다며, 그 부분만 우리를 더 촘촘히 쪼개라고 합니다.

장난감에서도 우리 칸 크기를 바꿔 가며 재 봤습니다.

![우리 촘촘함에 따른 오차와 잘린 조각 수](/images/tech-art/amd-tetrahedral-cages/cage_resolution.png)
*제 장난감 결과. 왼쪽: 우리 꼭짓점이 12개면 최대 3.3cm, 37개면 5mm, 91개면 1.3mm 어긋납니다. 오른쪽: 칸이 작아질수록 잘린 조각이 늘고, 원래 면이 큰 거친 잎일수록 더 많이 늘어납니다(선분 150개짜리 잎은 1.1배에서 2.3배까지).*

**둘째, 잘린 만큼 조각이 늘어납니다.**
삼각형을 삼각뿔 경계로 자르니 삼각형 수가 늘지요. 논문 표로는 삼각형이 1.3배에서 2.3배, 꼭짓점은 1.4배에서 3.7배 늘었답니다.
제 장난감 숫자도 그 범위에 들어가더군요.
대신 이 조각들은 같은 물체의 모든 복사본이 함께 쓰니까, 풀이 만 포기면 늘어난 값도 만 분의 일로 나눠지는 셈입니다.

**셋째, 이음매에 틈이 생길 수 있습니다.**
옆 칸과 맞닿은 면에서 소수점 오차로 광선이 빠져나갈 수 있거든요.
논문은 삼각뿔을 아주 살짝(2.5×10⁻⁶) 부풀려 겹치게 해서 막았는데, 구 실험에서 이걸 안 하면 광선 0.01% 가 새고, 하면 하나도 안 샜답니다.
완벽하게 틈을 없애는 방법도 따로 실었지만, 하드웨어 대신 셰이더로 돌려야 해서 그리는 시간이 19배에서 80배 늘어나 참고용으로만 뒀습니다.

**넷째, 광선 쪽 일이 조금 늘어납니다.**
삼각뿔을 거칠 때마다 인스턴스에 들어갔다 나오니까요.
그래서 그리는 시간만 보면 보통 방식보다 살짝 느립니다. 대신 고치는 시간과 메모리에서 크게 이기는 거고요.

노멀(면의 방향)은 삼각뿔 변환의 역전치 행렬로 돌리고, 뼈로 움직이는 물체는 맞은 삼각형의 원래 노멀 3개를 가져와 스키닝해서 원래 모양처럼 보이게 했답니다.

## 숫자로 보면

논문 숫자를 몇 개만 옮겨 보겠습니다. 모두 Radeon RX 9070 XT 기준입니다.

- 여러 장면을 합친 대표 장면: 삼각형 5억 8,400만 개, 삼각뿔 280만 개, 한 프레임 12.43ms, 메모리 770MB. 그중 우리를 움직이고 위층을 다시 짓는 데 9.66ms, 그리는 데 2.42ms.
- 풀 덤불 500개: 보통 방식보다 전체 시간이 최대 9배 적고, 메모리는 16.1배 적었습니다.
- 식물 2만 5천 포기: 가장 자세한 단계로는 삼각형 28억 개인데, 거리별 단계를 섞어 한 프레임에 약 5억 개로 줄이고 60fps 넘게 레이 트레이싱했습니다.

눈여겨볼 건 첫 줄입니다.
시간의 78% 가 '우리 움직이고 위층 다시 짓기'에 들어갑니다.
삼각형이 아니라 삼각뿔 수가 병목이 되는 거지요. 그러니 우리를 얼마나 성기게 잡느냐가 곧 성능입니다.

## 이번에 공개된 것

12월 9일 글이 바로 이 연구 코드 공개 소식입니다.
'AMD WorldMotion' 연구 SDK 라는 이름으로, 헤더 하나짜리 C++ 라이브러리와 우리 만드는 도구 두 개, 예제 다섯 개(DXR 셋, 벌컨 둘)가 들어 있습니다. 라이선스는 zlib 이고요.

![2,500명 관중 데모](https://gpuopen.com/images/worldmotion-tetcage-2500-spectators.DEOenYAH.jpg)
*삼각형 2만 5천 개짜리 관중 2,500명이 따로 움직이는 데모. (출처: [원문](https://gpuopen.com/learn/amd-worldmotion-tetcageapi/))*

우리 만드는 도구가 논문보다 훨씬 똑똑해졌더군요.

- 정적인 물체나 같은 구조의 OBJ 애니메이션용 도구는 격자나 삼각뿔 하나에서 시작해, 어긋남이 큰 곳에만 삼각뿔을 더 넣는 방식으로 우리를 다듬습니다.
- 뼈 애니메이션(glTF)용 도구는 일반 스키닝(LBS)과 듀얼 쿼터니언 스키닝(DQS)을 고를 수 있고, 삼각뿔이 뒤집혀 접히는 곳을 고치거나, 삼각뿔 개수 예산 안에서 접히지 않는 우리를 찾는 느린 모드도 있습니다.

다만 원문이 여러 번 강조합니다.
연구용 코드이고, 엔진에 바로 꽂아 쓰는 기능이 아니며, GPU 로 우리를 만드는 경로는 아직 매우 실험적이라고요.

GPC 2026 에서는 AMD 의 다층 가속 구조(RT-MLAS)와 함께 큰 게임 월드에 쓰는 사례도 발표했답니다.

## 생각해 볼 만한 것

저는 이 방법을 보면서 옛날 '래티스 변형'이 떠올랐습니다.
3D 툴에서 물체를 성긴 상자 격자에 넣고 격자만 주물러서 모양을 바꾸던 그거 말이지요.
아티스트한테는 수십 년 된 익숙한 도구인데, 그걸 레이 트레이싱 하드웨어의 인스턴스 변환과 엮으니 전혀 새로운 기법이 됐습니다.
새 기술이 꼭 새 아이디어에서 나오는 건 아니구나 싶더군요.

어디에 맞는지도 분명합니다.
논문 스스로 바람에 흔들리는 풀과 나무, 군중, 멀리 있는 캐릭터, 애니메이션 LOD 를 꼽습니다.
반대로 폭발처럼 모양이 쪼개지는 것, 딱딱한 물체(그냥 인스턴스가 낫지요), 천처럼 잔주름이 중요한 것, 화면 한가운데 주인공의 관절 같은 데는 안 맞는다고 합니다.

그러니 결국 '주인공은 제대로, 배경 수만 개는 우리로' 같은 나눠 쓰기가 될 것 같습니다.
어제 엔비디아 글에서 본 "화면 오차로 정한다"는 생각과도 잘 섞일 것 같고요. 멀수록 우리를 성기게 하면 되니까요.

하나 더, 우리를 만드는 일이 아티스트 손에 남는다는 점도 눈에 띕니다.
어디를 촘촘히 할지, 관절을 어떻게 감쌀지, 삼각뿔 예산을 얼마로 할지...
도구가 자동으로 해 주긴 하지만 결과가 마음에 안 들 때 만지는 건 결국 테크니컬 아티스트겠지요.
레이 트레이싱 시대에도 "대충 감싸는 기술"은 계속 쓸모가 있겠습니다. ㅋㅋ

## 더 보기

- [Building and rendering tetrahedral cages for animated geometry](https://gpuopen.com/learn/amd-worldmotion-tetcageapi/) — 오늘 소개한 코드 공개 글 (AMD GPUOpen)
- [Ray tracing massive amounts of animated geometry using tetrahedral cages](https://gpuopen.com/learn/ray-tracing-massive-amounts-animated-geometry/) — 방법을 처음 소개한 글
- [논문 PDF](https://gpuopen.com/download/TetrahedralMeshes_AuthorsVersion.pdf) — Gruen 외, HPG 2026
- [AMDWorldMotionResearch-SDK](https://github.com/GPUOpen-LibrariesAndSDKs/AMDWorldMotionResearch-SDK) — 공개된 코드
- [GPC 2026 발표 자료: Ray Tracing Large Dynamic Game Worlds on AMD GPUs](https://gpuopen.com/download/GPC2026_Ray_Tracing_Large_Dynamic_Game_Worlds_on_AMD_GPUs.pdf)
