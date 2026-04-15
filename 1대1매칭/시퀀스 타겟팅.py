# -*- coding: utf-8 -*-
"""
Created on Fri Jan  9 17:14:32 2026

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


# 🔹 컬럼 생성
columns = []
for i in range(0, 60):
    columns.append(f'HR_{i+1}')
    columns.append(f'RR_{i+1}')
columns.append("Target")




# for i in range(400000, n - day):
for i in range(n - day):
    base_value = df.iloc[i, 0]
    time = df.iloc[i, 2]
    print('check6_' + str(i + 1))
    # 🔹 [조건 1] i부터 i + hour까지 0열이 똑같은지 확인
    if (df.iloc[i:i + hour, 0] == base_value).all():
        
        # ✅ 조건 1 통과 → 데이터 수집 (flattened 생성)
        window_df = df.iloc[i:i + hour, [3, 4]]
        flattened = window_df.values.flatten().tolist()
        
        # 🔹 [조건 2] i부터 i + day까지도 0열이 똑같은지 확인
        if (df.iloc[i:i + day, 0] == base_value).all():
            
            # ✅ 조건 2 통과 → 패턴 매칭 및 최종 저장
            target_val = str(df.iloc[i + day, 5])
            label = 1 if pattern.search(target_val) else 0
            
            # [기준값 + hour까지의 데이터 + day 기준 라벨] 합체
            output_rows.append(flattened + [label])
            
        else:
            # hour까지는 같지만 day까지는 다른 경우 (예: 날짜가 중간에 바뀜)
            # 수집을 안 하거나, 라벨 없이 데이터만 넣을지 결정해야 합니다.
            # 일단은 'day까지 똑같을 때 진행'하신다고 했으니 여기서는 pass 합니다.
            pass
     
# df2 = pd.DataFrame(output_rows, columns=columns)


# # 나중에 추가할 때 (mode='a', if_sheet_exists='overlay' 등 활용)
# with pd.ExcelWriter("C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭/sequence_case.xlsx", mode='a', engine='openpyxl', if_sheet_exists='overlay') as writer:
#     df2.to_excel(writer, index=False, header=False, startrow=writer.sheets['Sheet1'].max_row)
    
    
df1 = pd.DataFrame(output_rows, columns=columns)

# print(result_df)
df1.to_excel("C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭/sequence_case.xlsx", index = False)
    
