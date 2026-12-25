"""
03_탐색_풀이.py - 3장 '직접 해 보기' 풀이

실행 (프로젝트 폴더에서):  python answers/03_탐색_풀이.py
그래프는 images/연습_*.png 로 저장된다.
"""
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

sns.set_theme(style="whitegrid", font="Malgun Gothic")          # 한글 글꼴 (Mac 은 AppleGothic)
last = pd.read_csv("data/clean/커피_최근분기.csv", dtype={"분기": str, "행정동코드": str})
EOK = 100_000_000                                               # 1억

# ── 1번: 자치구별 요일 매출 비중 ──
days = ["월", "화", "수", "목", "금", "토", "일"]
week = last.groupby("자치구")[days].sum()
week = week.div(week.sum(axis=1), axis=0) * 100                 # 줄(자치구)마다 합으로 나눠 비중(%)으로
week["주말"] = week["토"] + week["일"]
week = week.sort_values("주말", ascending=False)
print("[1] 주말 비중 상위 3:", week["주말"].head(3).round(1).to_dict())
print("    주말 비중 하위 3:", week["주말"].tail(3).round(1).to_dict())

fig, ax = plt.subplots(figsize=(8, 8))
sns.heatmap(week[days], annot=True, fmt=".0f", cmap="YlOrBr", ax=ax)
ax.set_title("자치구별 요일 매출 비중 (%) - 주말 비중이 높은 순")
fig.tight_layout()
fig.savefig("images/연습_요일히트맵.png", dpi=120)

# ── 2번: 자치구 하나만 골라 행정동별 매출 ──
gu = "마포구"                                                   # 내가 보고 싶은 자치구로 바꾼다
d = last[last["자치구"] == gu].sort_values("매출액", ascending=False)
print(f"[2] {gu} 매출 상위 3 (억 원):", dict(zip(d["행정동"].head(3), (d["매출액"] / EOK).round(1))))
top = d.sort_values("점포당매출", ascending=False).head(3)
print("    점포당 매출 상위 3 (백만 원):", dict(zip(top["행정동"], (top["점포당매출"] / 1e6).round(1))))

fig, axes = plt.subplots(1, 2, figsize=(12, 6))                 # 왼쪽: 총매출, 오른쪽: 점포당 매출
sns.barplot(x=d["매출액"] / EOK, y=d["행정동"], color="#6F4E37", ax=axes[0])
sns.barplot(x=d["점포당매출"] / 1e6, y=d["행정동"], color="#C08552", ax=axes[1])
axes[0].set(title=f"{gu} 행정동별 매출", xlabel="억 원", ylabel="")
axes[1].set(title="점포 1곳당 매출", xlabel="백만 원", ylabel="")
fig.tight_layout()
fig.savefig("images/연습_자치구하나.png", dpi=120)

# ── 3번: 직장인구와 매출의 산점도 + 회귀선 ──
d = last.dropna(subset=["직장인구"])                            # 직장인구가 빈 동은 그릴 수 없으니 뺀다
fig, ax = plt.subplots(figsize=(8, 5.5))
sns.regplot(x=d["직장인구"] / 10_000, y=d["매출액"] / EOK, ax=ax,
            scatter_kws={"alpha": 0.4, "color": "#C08552"},     # 점: 반투명 (겹친 곳이 진해 보인다)
            line_kws={"color": "#6F4E37"})                      # 회귀선
ax.set(title="직장인구와 커피 매출", xlabel="직장인구 (만 명)", ylabel="매출 (억 원)")
fig.tight_layout()
fig.savefig("images/연습_회귀선.png", dpi=120)
print("[3] 직장인구와 매출의 상관계수:", round(d["직장인구"].corr(d["매출액"]), 2))
