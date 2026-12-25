"""
04_점수_풀이.py - 4장 '직접 해 보기' 풀이

실행 (프로젝트 폴더에서):  python answers/04_점수_풀이.py
scoring.py 는 고치지 않고 함수만 가져다 쓴다. (고치면 웹 서비스 점수까지 바뀐다)
"""
import sys

import pandas as pd

sys.path.insert(0, "analysis")                                  # analysis/scoring.py 를 가져오기 위해
from scoring import DEFAULT_WEIGHTS, INDICATORS, add_growth, startup_score  # noqa: E402

q = pd.read_csv("data/clean/커피_분기별.csv", dtype={"분기": str, "행정동코드": str})
last = pd.read_csv("data/clean/커피_최근분기.csv", dtype={"분기": str, "행정동코드": str})
base = add_growth(last, q)
base = base[base["점포수"] >= 10].copy()                        # 4장과 같은 기준: 점포 10곳 이상
top10 = startup_score(base, DEFAULT_WEIGHTS).head(10)           # 원래 상위 10곳 (비교용)
names = set(top10["행정동코드"])


def report(title, ranked):
    """상위 5곳과, 원래 상위 10곳 가운데 몇 곳이 남았는지 보여 준다"""
    new = ranked.head(10)
    print(f"{title}\n   상위 5: {', '.join(new['행정동'].head(5))}"
          f"\n   원래 상위 10곳 중 {len(names & set(new['행정동코드']))}곳이 남았다")


# ── 1번: 아침 장사 위주 점수 ──
times = ["06~11시", "11~14시", "14~17시", "17~21시", "21~24시", "00~06시"]
base["아침비중"] = base["06~11시"] / base[times].sum(axis=1) * 100
INDICATORS["아침"] = ("아침비중", True)                         # 지표 하나 추가 (이 파일이 도는 동안만)
report("[1] 아침 40 · 매출 30 · 수요 20 · 성장 0 · 안정 10",
       startup_score(base, {"매출": 0.3, "수요": 0.2, "성장": 0.0, "안정": 0.1, "아침": 0.4}))
del INDICATORS["아침"]                                          # 2·3번은 원래 지표 4개로

# ── 2번: 폐업률을 최근 4개 분기 평균으로 ──
recent = sorted(q["분기"].unique())[-4:]                        # 분기를 줄 세워 뒤에서 4개
mean4 = q[q["분기"].isin(recent)].groupby("행정동코드")["폐업률"].mean()
base2 = base.copy()
base2["폐업률"] = base2["행정동코드"].map(mean4)                # 코드로 짝을 찾아 값을 바꿔 넣는다
print("평균에 쓴 분기:", recent)
report("[2] 폐업률 4개 분기 평균", startup_score(base2, DEFAULT_WEIGHTS))

# ── 3번: 최소-최대 대신 순위 백분위 ──
base3 = base.copy()
base3["추천점수"] = 0.0
for name, (col, higher) in INDICATORS.items():
    pct = base3[col].rank(pct=True, ascending=higher) * 100     # 낮을수록 좋은 지표는 거꾸로 순위를 매긴다
    base3["추천점수"] += pct.fillna(50) * DEFAULT_WEIGHTS[name]
report("[3] 순위 백분위", base3.sort_values("추천점수", ascending=False))
