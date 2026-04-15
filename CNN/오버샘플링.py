# -*- coding: utf-8 -*-
"""
Created on Thu Feb 12 14:37:23 2026

@author: rladb
"""

import pandas as pd
from sklearn.utils import resample

# 1. 아까 저장했던 엑셀 파일 읽기
input_file = 'C:/Users/1/Desktop/CNN/SPL_train.xlsx'
df = pd.read_excel(input_file)

# 2. 각 라벨(0, 1, 2)별로 데이터 분리
df_0 = df[df.iloc[:, 2] == 0]
df_1 = df[df.iloc[:, 2] == 1]
df_2 = df[df.iloc[:, 2] == 2]

# 3. 가장 많은 데이터 개수 확인
max_size = max(len(df_0), len(df_1), len(df_2))

def upsample(df_subset, target_size):
    # 데이터가 비어있는 경우 방지
    if len(df_subset) == 0: return df_subset
    return resample(df_subset, 
                    replace=True,      # 중복 추출 허용 (오버샘플링 핵심)
                    n_samples=target_size, # 목표 개수
                    random_state=42)   # 결과 재현을 위한 고정값

# 4. 각 클래스별로 오버샘플링 진행
df_0_upsampled = upsample(df_0, max_size)
df_1_upsampled = upsample(df_1, max_size)
df_2_upsampled = upsample(df_2, max_size)

# 5. 데이터 다시 합치기
df_final = pd.concat([df_0_upsampled, df_1_upsampled, df_2_upsampled])

# 6. 결과 확인 및 저장
print("--- 오버샘플링 후 데이터 개수 ---")
print(df_final.iloc[:, 2].value_counts())

output_file = 'C:/Users/1/Desktop/CNN/SPL_train_oversampled.xlsx'
df_final.to_excel(output_file, index=False)
print(f"\n✅ 오버샘플링 완료! '{output_file}' 파일이 생성되었습니다.")