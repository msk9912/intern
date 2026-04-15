# -*- coding: utf-8 -*-
"""
Created on Wed Jan  7 17:34:03 2026

@author: 1
"""

import pandas as pd

df = pd.read_excel("C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭/interpoled_case.xlsx")

window_size = 59
n = len(df)

output_rows = []

for i in range(n):
    # 🔹 행 수 부족하면 스킵
    if i + window_size >= n:
        continue

    base_value = df.iloc[i, 0]

    # 🔹 0열이 모두 동일한지 검사
    if not (df.iloc[i:i + window_size + 1, 0] == base_value).all():
        continue  # 하나라도 다르면 수집 안 함

    # 🔹 조건 통과 → 데이터 수집
    window_df = df.iloc[i:i + window_size + 1, [4, 5]]
    flattened = window_df.values.flatten().tolist()

    output_rows.append([base_value] + flattened)


# 🔹 컬럼 생성
columns = ['Enrollment']
for i in range(60):
    columns.append(f'HR_{i+1}')
    columns.append(f'RR_{i+1}')

result_df = pd.DataFrame(output_rows, columns=columns)

print(result_df)
# result_df.to_excel("C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭/sequence_case.xlsx")