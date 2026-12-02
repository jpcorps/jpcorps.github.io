---
title: "3D 게임을 만화책 그림처럼 — 외곽선, 빗금 그림자, 하얀 점 하이라이트로 '뫼비우스 스타일' 만들기 읽기"
date: 2026-12-02T07:30:00+09:00
draft: false
categories: ["테크니컬 아트"]
tags: ["포스트 프로세스", "외곽선", "소벨 필터", "NPR", "셰이더", "웹GL"]
source_url: "https://blog.maximeheckel.com/posts/moebius-style-post-processing"
source_title: "Moebius-style post-processing and other stylized shaders"
source_author: "Maxime Heckel"
summary: "3D 화면에 펜으로 그린 듯한 외곽선과 빗금 그림자를 입히는 법. 깊이와 법선 그림 두 장에 '소벨 필터'를 걸고, 선을 살짝 떨리게 하는 것만으로 손맛이 나는 과정을 쉽게 풀어 봅니다."
image: "https://assets.maximeheckel.com/images/blog/outline_after.png?w=1920&q=100"
---

> 원문: [Moebius-style post-processing and other stylized shaders](https://blog.maximeheckel.com/posts/moebius-style-post-processing) — Maxime Heckel (2024년 3월)

## 게임 화면이 만화책처럼 보이게 하고 싶다면

요즘 게임 대부분은 '물리 기반 렌더링(PBR)'으로 그립니다. 빛이 실제 세계처럼 튕기게 계산해서 사진 같은 화면을 만드는 방식이지요.
그런데 가끔 정반대가 필요할 때가 있습니다. 사진이 아니라 **그림**처럼 보이게 하고 싶을 때요.

이런 걸 '비사실적 렌더링(NPR, Non-Photorealistic Rendering)'이라고 부릅니다. 툰 셰이더도 그 한 갈래입니다.

오늘 소개할 글은 그중에서도 프랑스 만화가 장 지로, 필명 **뫼비우스**의 그림체를 3D 화면에 입히는 이야기입니다. 〈사블〉이나 〈시너지〉 같은 게임에서 본 분도 계실 겁니다.
뫼비우스 그림의 특징은 세 가지입니다. 가는 펜 외곽선, 빗금으로 채운 그림자, 그리고 외곽선까지 둘러 놓은 하얀 점 하이라이트.

저자 Maxime Heckel 은 웹에서 3D 를 그리는 three.js 로, 이 세 가지를 **화면을 다 그린 뒤에 덧씌우는 방식**(포스트 프로세싱)으로 만들어 냅니다. 모델이나 재질을 하나하나 고치지 않고 어떤 장면 위에든 얹을 수 있다는 게 장점입니다.
웹 이야기지만 원리는 어느 엔진에나 통하니, 유니티나 언리얼 쓰시는 분들도 편하게 읽어 보세요.

## 먼저 재료 두 장: 깊이 그림과 법선 그림

외곽선을 그리려면 "어디가 물체의 경계인지" 알아야 합니다. 저자는 화면을 두 번 더 그려서 그 단서를 얻습니다.

- **깊이 그림**: 각 픽셀이 카메라에서 얼마나 먼지를 담은 흑백 그림. 물체와 배경 사이에서는 깊이가 확 바뀝니다.
- **법선 그림**: 각 픽셀의 표면이 어느 쪽을 보고 있는지를 색으로 담은 그림. 모서리처럼 면의 방향이 확 바뀌는 곳을 찾을 수 있습니다.

법선 그림은 장면 속 모든 물체의 재질을 "표면 방향을 색으로 찍어 주는 재질"로 한꺼번에 바꿔 끼운 채 한 번 더 그려서 얻습니다. 메시마다 따로 재질을 만들 필요가 없지요.
결국 한 프레임에 세 번 그리는 셈입니다. 깊이 한 번, 법선 한 번, 그리고 이 둘을 읽으면서 최종 화면에 선을 얹는 마지막 한 번.

왜 둘 다 필요할까요? 깊이만 쓰면 물체와 배경 사이의 **바깥 윤곽선**만 나옵니다. 땅 위에 놓인 상자 모서리처럼 깊이가 별로 안 변하는 안쪽 선은 못 찾거든요. 이때 법선이 도와줍니다.

## 소벨 필터: 이웃과 비교해서 '변화'를 찾기

경계를 찾는 도구가 '소벨 필터'입니다. 이름은 거창한데 하는 일은 단순합니다.

한 픽셀을 가운데 두고 둘레 아홉 칸의 값을 가져와, 칸마다 정해 둔 숫자를 곱해서 더합니다. 왼쪽과 오른쪽 값이 비슷하면 서로 상쇄되어 0 에 가깝고, 한쪽이 확 크면 큰 값이 나옵니다. **"여기서 값이 급하게 변한다"를 숫자로 알려 주는 것**이지요.
가로 방향용과 세로 방향용 두 벌을 쓰고, 둘을 합쳐서 변화의 세기를 구합니다.

![소벨 필터의 3x3 칸이 픽셀 주변에 얹히는 모습을 그린 도식](https://assets.maximeheckel.com/images/blog/sobel_matrix_kernel.png?w=1920&q=100)
*한 픽셀 주변 3x3 칸에 숫자를 곱해서 변화를 읽는 원리. (출처: [원문](https://blog.maximeheckel.com/posts/moebius-style-post-processing))*

이걸 깊이 그림에 걸면 바깥 윤곽선이, 법선 그림에 걸면 안쪽 모서리가 나옵니다. 저자는 둘을 더하되 깊이 쪽에 25 배쯤 가중치를 줍니다. 법선만으로는 놓치는 안쪽 선이 생겨서, 깊이를 더 믿도록 조절한 값입니다.

![깊이와 법선에 소벨을 각각 걸고 결과를 합치는 과정을 그린 도식](https://assets.maximeheckel.com/images/blog/sobel_depth_normal_v2.png?w=1920&q=100)
*깊이에서 나온 선과 법선에서 나온 선을 합치면 윤곽선이 완성됩니다. (출처: [원문](https://blog.maximeheckel.com/posts/moebius-style-post-processing))*

굳이 코드로 쓰면 감각은 이 정도입니다. 제가 원리만 보이게 새로 쓴 예시입니다.

```glsl
// 한 픽셀 주변의 깊이 값으로 '변화량'을 구한다 (설명용 예시)
float edgeAt(vec2 uv, vec2 texel) {
  float tl = depth(uv + texel * vec2(-1.0,  1.0));
  float t  = depth(uv + texel * vec2( 0.0,  1.0));
  float tr = depth(uv + texel * vec2( 1.0,  1.0));
  float l  = depth(uv + texel * vec2(-1.0,  0.0));
  float r  = depth(uv + texel * vec2( 1.0,  0.0));
  float bl = depth(uv + texel * vec2(-1.0, -1.0));
  float b  = depth(uv + texel * vec2( 0.0, -1.0));
  float br = depth(uv + texel * vec2( 1.0, -1.0));

  float gx = -tl - 2.0 * l - bl + tr + 2.0 * r + br;
  float gy = -tl - 2.0 * t - tr + bl + 2.0 * b + br;
  return sqrt(gx * gx + gy * gy);
}
```

이 값이 크면 선, 작으면 선 없음. 선의 굵기는 "옆 칸을 몇 픽셀 떨어진 곳에서 가져오느냐"로 조절합니다.

## 선을 살짝 떨리게 하면 갑자기 '손으로 그린' 느낌이 난다

여기까지 하면 외곽선은 나오지만 자로 그은 듯 너무 반듯합니다. 뫼비우스의 펜선은 그렇지 않지요.
저자의 해결책이 재미있습니다. **이웃 값을 가져오는 위치를 픽셀마다 조금씩 흔드는 것**입니다. 픽셀 좌표로 만든 난수에 사인과 코사인을 곱해서, 소벨의 아홉 칸 위치를 모두 같은 양만큼 밀어 줍니다.
주파수를 낮게 잡으면 짧게 달달 떨리는 대신 길게 출렁이는 선이 되어 손으로 그은 느낌이 납니다.

![떨림을 넣기 전의 반듯한 외곽선](https://assets.maximeheckel.com/images/blog/outline_before.png?w=1920&q=100)
*떨림을 넣기 전: 반듯하고 기계적인 선. (출처: [원문](https://blog.maximeheckel.com/posts/moebius-style-post-processing))*

![떨림을 넣은 뒤의 외곽선](https://assets.maximeheckel.com/images/blog/outline_after.png?w=1920&q=100)
*떨림을 넣은 뒤: 같은 장면인데 훨씬 그림 같습니다. (출처: [원문](https://blog.maximeheckel.com/posts/moebius-style-post-processing))*

저자도 "미묘한데 전체를 바꿔 놓는다"고 합니다. 코드 몇 줄로 이 정도 차이가 난다는 게 포스트 프로세싱의 매력이지요.

## 어두운 곳은 빗금으로 채운다

다음은 그림자입니다. 이 글의 그림자는 진짜 그림자 계산이 아니라, **화면 색의 밝기**를 보고 어두운 곳에 무늬를 얹는 방식입니다. 완벽한 방법은 아니지만 "충분히 쓸 만하다"고 저자도 인정합니다.

원리는 이렇습니다.

1. 픽셀의 밝기를 구한다.
2. 어두울수록 더 많은 종류의 빗금을 겹쳐 그린다.

원문 코드에서는 가로줄, 세로줄, 대각선 세 종류를 쓰고, 8픽셀 간격마다 1픽셀 굵기로 선을 긋습니다. 대각선은 가장 넓은 범위(꽤 밝은 곳)까지 그려지고, 세로줄은 그보다 어두운 곳, 가로줄은 가장 어두운 곳에만 더해집니다.
그래서 **밝은 쪽 그림자는 대각선 한 겹, 더 어두우면 두 겹, 가장 어두우면 세 겹**이 겹칩니다. 만화에서 그림자가 짙을수록 선이 촘촘해지는 것과 같은 원리지요.

![빗금 그림자를 넣기 전의 장면](https://assets.maximeheckel.com/images/blog/shadow_before.png?w=1920&q=100)
*빗금을 넣기 전. (출처: [원문](https://blog.maximeheckel.com/posts/moebius-style-post-processing))*

![빗금 그림자를 넣은 뒤의 장면](https://assets.maximeheckel.com/images/blog/shadow_after.png?w=1920&q=100)
*빗금을 넣은 뒤. 선 굵기와 떨림을 외곽선과 똑같이 맞춰서 한 사람이 그린 것처럼 보입니다. (출처: [원문](https://blog.maximeheckel.com/posts/moebius-style-post-processing))*

선의 굵기와 떨림 값을 외곽선과 같이 쓰는 게 은근히 중요합니다. 따로 놀면 금방 티가 나거든요.

참고로 "배경이 어두운 색일 때 배경까지 빗금이 쳐지는" 문제는 깊이가 아주 먼 픽셀은 건너뛰는 식으로 피했습니다.

## 하얀 점 하이라이트, 그리고 숨은 함정

세 번째 특징은 윤곽선이 둘러진 하얀 하이라이트입니다. 이 선도 소벨로 그리려면 하이라이트 정보가 **법선 그림 안에** 있어야 합니다.
그래서 저자는 반사광 계산을 최종 화면이 아니라 법선 재질 쪽에서 하고, 일정 세기를 넘으면 그냥 새하얀 색으로 찍어 버립니다. 점으로 딱 끊겨 보이고, 그 가장자리를 소벨이 알아서 선으로 둘러 줍니다.
빛을 받아 밝은 쪽 정보는 알파 채널에 실어 두었다가 마지막 단계에서 더해 주고요. 그래야 밝게 비춘 곳에 빗금이 과하게 들어가지 않습니다.

마지막 완성 장면에서는 함정도 하나 만났다고 합니다. 바닥을 울퉁불퉁하게 움직이게 했는데, 법선 그림에는 그 움직임이 반영되지 않아서 바닥 윤곽선이 사라진 겁니다. 법선을 그릴 때 바닥에만 따로 같은 변형을 적용하는 재질을 끼워 해결했고, 저자는 "썩 자랑스럽지는 않지만 잘 돌아간다"고 솔직하게 적어 둡니다.

## 생각해 볼 만한 것

- 이 글에서 인상적인 건 기술의 화려함보다 **재료의 단순함**입니다. 깊이와 법선, 이웃 아홉 칸 비교, 몇 개의 임계값. 그것만으로 "그림 같은 화면"이 나옵니다.
- 원문에 나오는 숫자들(가중치 25, 임계값 몇 개, 하이라이트 세기)은 저자가 눈으로 보며 맞춘 값입니다. 장면이 바뀌면 다시 맞춰야 할 수 있습니다.
- 밝기로 그림자를 판단하는 방식은 어두운 재질과 그림자를 구분하지 못합니다. 그림자 정보를 따로 받아 쓰는 방식이 더 정확하겠지만, 그만큼 손이 갑니다.
- 원문에는 다른 개발자가 법선 그림을 깊이에서 복원하거나 G-버퍼를 쓰는 방법을 제안했다는 이야기도 나옵니다. 저자는 그 길이 당시엔 벅차 보여서 택하지 않았다고 하고요. 쉬운 길로 하루 이틀 만에 완성품을 만들어 보는 태도도 배울 만하지요.

## 더 보기

- 원문: [Moebius-style post-processing and other stylized shaders](https://blog.maximeheckel.com/posts/moebius-style-post-processing) — Maxime Heckel. 직접 돌려 볼 수 있는 [완성 장면](https://r3f.maximeheckel.com/moebius)도 있습니다.
- 같은 효과를 유니티로 풀어낸 영상: [Moebius-style 3D Rendering](https://www.youtube.com/watch?v=jlKNOirh66E) — UselessGameDev. 원문 저자가 참고한 영상입니다.
- 연필로 스케치한 듯한 효과: [Sketchy Pencil Effect with Three.js Post-Processing](https://tympanus.net/codrops/2022/11/29/sketchy-pencil-effect-with-three-js-post-processing/) — Codrops
- 이 블로그의 지난 글: [80년대 셀 애니메이션을 언리얼로 흉내 내기 — 'Orbitals' 렌더링 이야기 읽기](https://jpcorps.com/posts/2026-11-25-orbitals-retro-anime-rendering/)
