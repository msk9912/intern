# -*- coding: utf-8 -*-
"""
Created on Thu Feb 12 14:43:33 2026

@author: rladb
"""

import pandas as pd
from sklearn.model_selection import train_test_split

# 1. 엑셀 파일 읽기
input_file = 'C:/Users/1/Desktop/CNN/SPL_label.xlsx' 
df = pd.read_excel(input_file)

# 2. 데이터 분할 (8:2 비율)
# test_size=0.2 : 20%를 테스트용으로 할당
# stratify=df.iloc[:, 2] : 3열(라벨)의 비율을 Train/Test에서 동일하게 유지
train_df, test_df = train_test_split(
    df, 
    test_size=0.2, 
    random_state=42,          # 실행할 때마다 결과가 같도록 고정
    stratify=df.iloc[:, 2]    # 라벨 열 기준 (0, 1, 2 비율 유지)
)

# 3. 결과 출력 (정확히 나눠졌는지 확인)
print("📊 데이터 분할 결과 확인")
print("-" * 30)
print(f"전체 데이터 수: {len(df)}")
print(f"Train 세트 수: {len(train_df)}")
print(f"Test 세트 수: {len(test_df)}")
print("-" * 30)
print("✅ Train 세트 라벨 분포:\n", train_df.iloc[:, 2].value_counts())
print("\n✅ Test 세트 라벨 분포:\n", test_df.iloc[:, 2].value_counts())

# 4. 각각 새로운 엑셀 파일로 저장
train_df.to_excel('C:/Users/1/Desktop/CNN/SPL_train.xlsx', index=False)
test_df.to_excel('C:/Users/1/Desktop/CNN/SPL_test.xlsx', index=False)

print("\n🎉 파일 저장이 완료되었습니다")