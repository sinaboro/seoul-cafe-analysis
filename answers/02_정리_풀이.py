"""
02_정리_풀이.py - 2장 '직접 해 보기' 풀이

실행 (프로젝트 폴더에서):  python answers/02_정리_풀이.py
"""
import pandas as pd

q = pd.read_csv("data/clean/커피_분기별.csv", dtype={"분기": str, "행정동코드": str})

# 1번: 매출액의 최솟값·최댓값
print(q["매출액"].describe().apply(lambda v: f"{v:,.0f}"))     # 큰 숫자를 쉼표 찍힌 글자로 바꿔 보여 준다
print("매출이 0 인 줄:", (q["매출액"] == 0).sum())              # True 는 1 로 세므로 sum() 이 개수가 된다

# 최솟값·최댓값이 어느 동, 어느 분기인지: idxmin()/idxmax() 는 그 줄의 번호를 돌려준다
cols = ["분기", "자치구", "행정동", "매출액", "점포수"]
print(q.loc[[q["매출액"].idxmin(), q["매출액"].idxmax()], cols].to_string(index=False, float_format="{:,.0f}".format))
