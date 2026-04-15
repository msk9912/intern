# -*- coding: utf-8 -*-
"""
Created on Fri Feb 13 16:37:34 2026

@author: rladb
"""

import pandas as pd

# 1. CSV 파일 읽기 (인코딩 에러 방지를 위해 encoding='cp949' 추가 가능)
df = pd.read_csv('C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/학습데이터/merge_Vs_cpr_bmi_1.csv', encoding='utf-8')

# 2. 'H_No' 열 기준 중복 제거 (첫 번째 값만 유지)
df_cleaned = df.drop_duplicates(subset=['No'], keep='first')

# 3. 새로운 CSV 파일로 저장
df_cleaned.to_csv('C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/학습데이터/filtered2.csv', index=False, encoding='utf-8-sig')