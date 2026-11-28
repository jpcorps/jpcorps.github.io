# 'Practical, efficient render graphs' 소개글용 장난감 렌더 그래프.
# 실행: python3 make_figures.py  (matplotlib 만 필요. 1~2초)
# 원문 코드를 옮긴 게 아니라, 원문이 설명한 생각(자원 타임라인 → 의존 관계 →
# 묶기·순서 바꾸기 → 메모리 겹쳐 쓰기)을 아주 작게 다시 짠 것입니다.
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle

KO_PATH = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
font_manager.fontManager.addfont(KO_PATH)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=KO_PATH).get_name()
plt.rcParams["axes.unicode_minus"] = False

# ---------------------------------------------------------------------------
# 1. 장난감 프레임: 패스마다 읽는 것(r)과 쓰는 것(w). 적힌 순서 = 기록 순서.
#    자원 크기(MB)는 지어낸 숫자입니다.
# ---------------------------------------------------------------------------
SIZE = {"컬링목록": 4, "깊이": 16, "G버퍼": 48, "AO원본": 8, "AO": 8,
        "그림자맵": 32, "그림자마스크": 8, "구름": 24, "HDR": 32}
PASSES = [
    ("컬링",       [],                                       ["컬링목록"]),
    ("G버퍼",      ["컬링목록"],                             ["깊이", "G버퍼"]),
    ("AO",         ["깊이"],                                 ["AO원본"]),
    ("AO 블러",    ["AO원본"],                               ["AO"]),
    ("그림자",     ["컬링목록"],                             ["그림자맵"]),
    ("그림자 마스크", ["그림자맵", "깊이"],                  ["그림자마스크"]),
    ("조명",       ["G버퍼", "깊이", "그림자마스크", "AO"],  ["HDR"]),
    ("반투명",     ["깊이"],                                 ["HDR"]),
    ("구름",       [],                                       ["구름"]),
    ("하늘 합성",  ["구름"],                                 ["HDR"]),
    ("후처리",     ["HDR"],                                  []),
]
NAMES = [p[0] for p in PASSES]


def timelines():
    """자원마다 '누가 언제 읽고/썼나' 목록. 연속된 읽기는 한 묶음(read group)."""
    tl = {}
    for i, (_, rs, ws) in enumerate(PASSES):
        for r in rs:
            tl.setdefault(r, []).append(("r", i))
        for w in ws:
            tl.setdefault(w, []).append(("w", i))
    return tl


def dependencies():
    """타임라인에서 의존 관계를 뽑는다. 쓰기는 앞의 모든 접근을, 읽기는 마지막 쓰기를 기다린다."""
    deps = {i: set() for i in range(len(PASSES))}
    for res, acc in timelines().items():
        last_write, reads_since = None, []
        for kind, i in acc:
            if kind == "r":
                if last_write is not None:
                    deps[i].add(last_write)
                reads_since.append(i)
            else:
                if reads_since:
                    deps[i].update(reads_since)       # 쓰기 전 읽기(WAR)
                elif last_write is not None:
                    deps[i].add(last_write)            # 쓰기 후 쓰기(WAW)
                last_write, reads_since = i, []
    return deps


DEPS = dependencies()


def batch_in_order():
    """기록 순서 그대로, 앞 묶음에 의존이 없으면 같은 묶음에 넣는다(선형 스캔)."""
    batch, cur = {}, 0
    members = []
    for i in range(len(PASSES)):
        if any(d in members for d in DEPS[i]):
            cur += 1
            members = []
        batch[i] = cur
        members.append(i)
    return batch


def batch_asap():
    """순서 바꾸기: 의존하는 패스들 묶음 바로 다음, 가능한 한 이른 묶음에 넣는다."""
    batch = {}
    for i in range(len(PASSES)):
        batch[i] = max((batch[d] + 1 for d in DEPS[i]), default=0)
    return batch


def lifetimes(batch):
    life = {}
    for res, acc in timelines().items():
        bs = [batch[i] for _, i in acc]
        life[res] = (min(bs), max(bs))
    return life


def alias(batch):
    """2차원(주소 × 시간) 채우기. 오래 사는 것부터, 들어갈 수 있는 가장 낮은 주소에."""
    life = lifetimes(batch)
    order = sorted(SIZE, key=lambda r: (-(life[r][1] - life[r][0]), -SIZE[r]))
    placed = {}
    for r in order:
        a0, a1 = life[r]
        clash = sorted((placed[q][0], placed[q][0] + SIZE[q]) for q in placed
                       if not (life[q][1] < a0 or a1 < life[q][0]))
        off = 0
        for lo, hi in clash:
            if off + SIZE[r] <= lo:
                break
            off = max(off, hi)
        placed[r] = (off, a0, a1)
    total = max(o + SIZE[r] for r, (o, _, _) in placed.items())
    return placed, total


def wiggle(batch):
    """원문 '패스 꿈틀거리기' 흉내: 뒤에서부터, 의존을 안 깨는 선에서 늦춰 보고 메모리가 줄면 받아들인다."""
    batch = dict(batch)
    users = {i: [j for j in DEPS if i in DEPS[j]] for i in DEPS}
    last = max(batch.values())
    for i in reversed(range(len(PASSES))):
        limit = min((batch[j] - 1 for j in users[i]), default=last)
        best, best_total = batch[i], alias(batch)[1]
        for b in range(batch[i] + 1, limit + 1):
            trial = dict(batch)
            trial[i] = b
            t = alias(trial)[1]
            if t < best_total:
                best, best_total = b, t
        batch[i] = best
    return batch


def barriers(batch):
    """묶음 경계 중, 앞 묶음의 결과를 기다리는 패스가 있는 곳 = 배리어 한 번(합쳐서)."""
    return sum(1 for b in range(1, max(batch.values()) + 1)
               if any(batch[i] == b and DEPS[i] for i in batch))


# ---------------------------------------------------------------------------
B_ORDER, B_ASAP = batch_in_order(), batch_asap()
B_WIG = wiggle(B_ASAP)
NO_ALIAS = sum(SIZE.values())
for name, b in [("기록 순서", B_ORDER), ("순서 바꿈", B_ASAP), ("꿈틀 후", B_WIG)]:
    print(f"{name}: 묶음 {max(b.values()) + 1}개, 배리어 {barriers(b)}번, "
          f"겹쳐 쓴 메모리 {alias(b)[1]} MB (안 겹치면 {NO_ALIAS} MB)")
    print("   ", [(NAMES[i], b[i]) for i in range(len(PASSES))])

COL = {"컬링": "#8c8c8c", "G버퍼": "#4c78a8", "AO": "#59a14f", "AO 블러": "#8cd17d",
       "그림자": "#b07aa1", "그림자 마스크": "#d4a6c8", "구름": "#f28e2b", "반투명": "#76b7b2", "조명": "#e15759",
       "하늘 합성": "#ff9d9a", "후처리": "#79706e"}

# ---------------------------------------------------------------------------
# 그림 1: 배리어가 GPU 를 비우는 모습 (개념도)
# ---------------------------------------------------------------------------
fig, axes = plt.subplots(2, 1, figsize=(9, 3.6), sharex=True)
def lane(ax, groups, title):
    t = 0
    for gi, g in enumerate(groups):
        for k, (n, dur) in enumerate(g):
            ax.add_patch(Rectangle((t + k * 0.15, k * 1.0), dur, 0.8, color=COL[n]))
            ax.text(t + k * 0.15 + dur / 2, k * 1.0 + 0.4, n, ha="center", va="center", fontsize=9, color="white")
        end = t + max(k * 0.15 + d for k, (n, d) in enumerate(g))
        t = end + 0.6
        if gi < len(groups) - 1:
            ax.axvline(end + 0.3, color="black", ls="--", lw=1)
    ax.set_title(title, loc="left", fontsize=10)
    ax.set_ylim(-0.2, 3)
    ax.set_yticks([])
    return t
lane(axes[0], [[("AO", 2)], [("그림자", 2)], [("구름", 2)], [("AO 블러", 1.5)]],
     "패스마다 배리어(점선): 하나 끝날 때까지 다음이 못 들어온다")
lane(axes[1], [[("AO", 2), ("그림자", 2), ("구름", 2)], [("AO 블러", 1.5)]],
     "서로 상관없는 패스를 한 묶음으로: 배리어 한 번, GPU 를 같이 채운다")
axes[1].set_xlim(-0.2, 11)
axes[1].set_xlabel("시간 →  (막대 길이는 지어낸 값)")
fig.tight_layout()
fig.savefig("fig1_barriers.png", dpi=150)

# ---------------------------------------------------------------------------
# 그림 2: 기록 순서 묶음 vs 순서 바꾼 묶음
# ---------------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
for ax, b, title in [(axes[0], B_ORDER, "기록 순서 그대로 묶기"), (axes[1], B_ASAP, "순서를 바꿔 '가능한 한 일찍'")]:
    slot = {}
    for i in range(len(PASSES)):
        k = slot.get(b[i], 0)
        slot[b[i]] = k + 1
        ax.add_patch(Rectangle((b[i] + 0.05, k + 0.05), 0.9, 0.9, color=COL[NAMES[i]]))
        ax.text(b[i] + 0.5, k + 0.5, NAMES[i].replace(" ", "\n") if len(NAMES[i]) > 5 else NAMES[i], ha="center", va="center", fontsize=8, color="white")
    nb = max(b.values()) + 1
    for x in range(1, nb):
        ax.axvline(x, color="black", ls="--", lw=1)
    ax.set_xlim(0, 9)
    ax.set_ylim(0, 4)
    ax.set_xticks([x + 0.5 for x in range(9)], [str(x + 1) for x in range(9)])
    ax.set_yticks([])
    ax.set_xlabel("묶음(batch) 번호")
    ax.set_title(f"{title}\n묶음 {nb}개 · 배리어 {barriers(b)}번", fontsize=10)
fig.tight_layout()
fig.savefig("fig2_batches.png", dpi=150)

# ---------------------------------------------------------------------------
# 그림 3: 메모리 겹쳐 쓰기 (가로 = 묶음 시간, 세로 = 주소)
# ---------------------------------------------------------------------------
RCOL = {"컬링목록": "#8c8c8c", "깊이": "#1f3b5a", "G버퍼": "#4c78a8", "그림자맵": "#b07aa1",
        "AO원본": "#59a14f", "AO": "#8cd17d", "그림자마스크": "#d4a6c8", "구름": "#f28e2b", "HDR": "#e15759"}
fig, axes = plt.subplots(1, 3, figsize=(12, 4.6), sharey=True)
panels = [(None, f"안 겹치면: {NO_ALIAS} MB"),
          (B_ASAP, None), (B_WIG, None)]
for ax, (b, title) in zip(axes, panels):
    if b is None:
        off = 0
        for r in SIZE:
            ax.add_patch(Rectangle((0, off), 6, SIZE[r], color=RCOL[r], ec="white"))
            ax.text(3, off + SIZE[r] / 2, r, ha="center", va="center", fontsize=8, color="white")
            off += SIZE[r]
        ax.set_xlim(0, 6)
    else:
        placed, total = alias(b)
        for r, (o, a0, a1) in placed.items():
            ax.add_patch(Rectangle((a0, o), a1 - a0 + 1, SIZE[r], color=RCOL[r], ec="white"))
            if SIZE[r] >= 8:
                ax.text((a0 + a1 + 1) / 2, o + SIZE[r] / 2, r, ha="center", va="center", fontsize=8, color="white")
        ax.axhline(total, color="black", lw=1)
        ax.set_xlim(0, max(b.values()) + 1)
        ax.set_xlabel("묶음 번호 (시간 →)")
        title = ("순서 바꾼 뒤 겹쳐 쓰기" if b is B_ASAP else "구름을 늦춘 뒤 겹쳐 쓰기") + f": {total} MB"
    ax.set_title(title, fontsize=10)
axes[0].set_ylabel("메모리 주소 (MB)")
axes[0].set_xticks([])
axes[0].set_ylim(0, NO_ALIAS + 4)
fig.tight_layout()
fig.savefig("fig3_aliasing.png", dpi=150)
print("그림 3장 저장")
