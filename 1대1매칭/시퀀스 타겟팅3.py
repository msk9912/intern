# -*- coding: utf-8 -*-
"""
Created on Fri Jan 30 14:57:27 2026

@author: 1
"""

import pandas as pd
import re
import numpy as np


# 단어 목록 (단독 단어만 매칭)
cpr_keys = [
    'compression', 'cpr', 'arrest', 'v-fib', 'vfib', 'v-tach', 'vtach', 'v.tach', 'v tach',
    'pea', 'pulseless', 'torsa', 'torse', 'defib', 'epi 1@', 'epi1@', 'epinephrine1@', 
    'epinephrine 1@', 'epi', 'epi1A', 'epi 1A', 'epi1amp', 'asyst', 'stol', 'a-sys', 
    'asys', 'epi 1amp', 'a-fib', 'afib', 'a fib', 'a.fib', '150J', '200J'
]  # 필요하면 추가 가능



# 단어별 정규식 패턴 미리 생성
pattern = re.compile(r"\b(" + "|".join(cpr_keys) + r")\b", re.IGNORECASE)




input_path = "C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭/interpoled_case.xlsx"
df = pd.read_excel(input_path)



data_values = df.iloc[:, [0, 3, 4, 5]].values
hour = 60
day = 1440
n = len(df)

output_rows = []


for i in range(n - day):
    base_value = df.iloc[i, 0]
# 🔹 [조건 1] i부터 i + hour까지 0열이 똑같은지 확인
    # 슬라이싱 후 비교 (리스트/배열 슬라이싱이 iloc보다 훨씬 빠릅니다)
    if np.all(data_values[i : i + hour, 0] == base_value):
        
        # ✅ 조건 1 통과 → 데이터 수집 (3, 4열 데이터 추출 및 평탄화)
        # data_values[i:i+hour, 1:3] 은 원래 df의 3,4열에 해당
        flattened = data_values[i : i + hour, 1:3].flatten().tolist()
        
        # 🔹 [조건 2] i부터 i + day까지 0열이 똑같은지 확인
        if np.all(data_values[i : i + day, 0] == base_value):
            
            # ✅ 수정된 로직: i부터 i + day 구간의 모든 3번 열(원본 5열) 데이터를 가져옴
            target_range_vals = data_values[i : i + day + 1, 3] # i부터 i+day까지 포함
            
            # 구간 내 하나라도 패턴이 매칭되는지 확인
            # (리스트 컴프리헨션과 any를 사용해 구간 내 하나라도 True면 1)
            is_match = any(pattern.search(str(val)) for val in target_range_vals)
            label = 1 if is_match else 0
            
            # 최종 행 추가
            output_rows.append(flattened + [label])

    if (i + 1) % 5000 == 0:
        print(f"Progress: {i + 1} / {n - day}")


# 🔹 컬럼 생성
columns = []
for i in range(0, 60):
    columns.append(f'HR_{i+1}')
    columns.append(f'RR_{i+1}')
columns.append("Target")


  
df1 = pd.DataFrame(output_rows, columns=columns)

# .xlsx 대신 .csv로 저장
output_csv_path = "C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭2/sequence_case.csv"

df1.to_csv(output_csv_path, index=False, encoding='utf-8-sig')