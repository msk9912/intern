# -*- coding: utf-8 -*-
"""
Created on Mon Jan  5 15:11:21 2026

@author: 1
"""

import pandas as pd

# 엑셀 불러오기
df1 = pd.read_excel("C:/Users/1/Desktop/1대1매칭/case정보추출.xlsx")
df2 = pd.read_excel("C:/Users/1/Desktop/1대1매칭/control정보추출.xlsx")

result_rows = []

# 1️⃣ 파일1의 A,B,C 값 기준 그룹화
grouped_df1 = df1.iloc[1:].groupby(df1.columns[1:].tolist(), sort=False)

for key, group in grouped_df1:
    # key = (A,B,C 값)
    # group = 파일1에서 해당 값이 있는 모든 행

    # 2️⃣ 파일2에서 일치 행 찾기
    matches = df2[df2.iloc[:, 1:].apply(lambda x: tuple(x) == key, axis=1)]

    # 파일1 중복 행 수, 파일2 일치 행 수
    n1 = len(group)
    n2 = len(matches)

    # 붙일 수 있는 최소 개수만 처리
    for idx in range(min(n1, n2)):
        row1 = group.iloc[idx]
        row2 = matches.iloc[idx]
        combined = [row1.iloc[0]] + row2.tolist()  # 파일1 첫 열 + 파일2 전체 행
        result_rows.append(combined)

# 컬럼 이름 지정
columns = [df1.columns[0]] + list(df2.columns)

# 결과 DataFrame 생성 후 저장
if result_rows:
    result_df = pd.DataFrame(result_rows, columns=columns)
    result_df.to_excel("C:/Users/1/Desktop/1대1매칭/Matched_case_control.xlsx", index=False)
    print("완료! 저장됨")
else:
    print("붙일 행이 없습니다.")