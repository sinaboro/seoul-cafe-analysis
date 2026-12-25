"""
09_지도_풀이.py - 9장 '직접 해 보기' 5·6번 풀이 (파이썬으로 하는 두 문제)

준비:  pip install shapely folium      (이 파일에서만 쓰므로 requirements.txt 에는 넣지 않는다)
실행 (프로젝트 폴더에서):  python answers/09_지도_풀이.py
"""
import json

import folium
import pandas as pd
from shapely import STRtree, points
from shapely.geometry import shape

stores = pd.read_csv("data/clean/커피숍_위치.csv")
last = pd.read_csv("data/clean/커피_최근분기.csv", dtype={"행정동코드": str})
score = pd.read_csv("data/clean/창업점수.csv", dtype={"행정동코드": str})
geo = json.load(open("data/clean/서울_행정동.geojson", encoding="utf-8"))

# ── 5번: 행정동마다 커피숍이 몇 곳인지 직접 세기 ──
areas = [shape(f["geometry"]) for f in geo["features"]]         # 경계선 → shapely 의 면(다각형)
codes = [f["properties"]["행정동코드"] for f in geo["features"]]
dots = points(stores["경도"], stores["위도"])                    # GeoJSON 과 같은 (경도, 위도) 순서
# STRtree 는 "이 점을 담은 면" 을 빨리 찾아 주는 목록이다. (점 번호, 면 번호) 짝을 돌려준다
dot_no, area_no = STRtree(areas).query(dots, predicate="within")
count = pd.Series([codes[i] for i in area_no]).value_counts()
print(f"[5] 점 {len(stores):,}개 중 {len(dot_no):,}개가 어느 동 안에 들어갔다")

last["인허가수"] = last["행정동코드"].map(count).fillna(0).astype(int)
top = last.sort_values("인허가수", ascending=False)[["자치구", "행정동", "인허가수", "점포수"]].head(5)
print(top.to_string(index=False))
print("    두 데이터의 상관계수:", round(last["인허가수"].corr(last["점포수"]), 2))

# ── 6번: folium 으로 같은 지도 그리기 ──
m = folium.Map(location=[37.5665, 126.978], zoom_start=11)
folium.Choropleth(
    geo_data=geo, data=score, columns=["행정동코드", "추천점수"],  # 첫 열: 잇는 열쇠, 둘째 열: 색칠할 값
    key_on="feature.properties.행정동코드",                      # 경계선 쪽 열쇠가 있는 곳
    fill_color="YlOrBr", nan_fill_color="#cccccc", fill_opacity=0.7, line_weight=1,
    legend_name="카페 창업 추천 점수",
).add_to(m)
m.save("images/연습_지도.html")                                  # 브라우저로 여는 HTML 파일이 된다
print("[6] 저장: images/연습_지도.html")
