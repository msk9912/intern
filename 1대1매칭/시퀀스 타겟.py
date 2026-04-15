# -*- coding: utf-8 -*-
"""
Created on Fri Jan  9 14:06:11 2026

@author: 1
"""

import pandas as pd
import re

print('check')
# 단어 목록 (단독 단어만 매칭)
cpr_keys = [
    'compression', 'cpr', 'arrest', 'v-fib', 'vfib', 'v-tach', 'vtach', 'v.tach', 'v tach',
    'pea', 'pulseless', 'torsa', 'torse', 'defib', 'epi 1@', 'epi1@', 'epinephrine1@', 
    'epinephrine 1@', 'epi', 'epi1A', 'epi 1A', 'epi1amp', 'asyst', 'stol', 'a-sys', 
    'asys', 'epi 1amp', 'a-fib', 'afib', 'a fib', 'a.fib', '150J', '200J'
]  # 필요하면 추가 가능

print('check2')

# 단어별 정규식 패턴 미리 생성
pattern = re.compile(r"\b(" + "|".join(cpr_keys) + r")\b", re.IGNORECASE)

print('check3')

df = pd.read_excel("C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭/interpoled_case.xlsx")

print('check4')

hour = 60
day = 1440
n = len(df)

output_rows = []

print('check5')


for i in range(1, n):
    
    print('check6_' + str(i + 1))
    
    # 🔹 행 수 부족하면 스킵
    if i + hour >= n:
        continue

    base_value = df.iloc[i, 0]

    # 🔹 0열이 모두 동일한지 검사
    if not (df.iloc[i:i + hour + 1, 0] == base_value).all():
        continue  # 하나라도 다르면 수집 안 함

    # 🔹 조건 통과 → 데이터 수집
    window_df = df.iloc[i:i + hour + 1, [4, 5]]
    flattened = window_df.values.flatten().tolist()

    output_rows.append([base_value] + flattened)
    
    print(df.iloc[i, 0])
    print(df.iloc[i + day, 5])
    # 🔹 행 수 부족하면 스킵
    if i + day >= n:
        continue
    
    if pattern.search(str(df.iloc[i + day, 5])) and (df.iloc[i:i + day, 0] == base_value).all():
        output_rows.append(1)
    else:
        output_rows.append(0)
        

    



# 🔹 컬럼 생성
columns = ['Enrollment']
for i in range(60):
    columns.append(f'HR_{i+1}')
    columns.append(f'RR_{i+1}')

result_df = pd.DataFrame(output_rows, columns=columns)

# print(result_df)
result_df.to_excel("C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭/sequence_case.xlsx")



