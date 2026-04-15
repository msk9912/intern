# -*- coding: utf-8 -*-
"""
Created on Thu Feb 12 16:50:49 2026

@author: rladb
"""

import pandas as pd

# CSV 파일 읽기
# 1열을 확인해야 하므로 index_col=False를 권장하며, 데이터에 따라 encoding을 조정하세요.
df = pd.read_csv('C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/학습데이터/control_VS_bmi_1.csv', encoding='utf-8-sig')

# 1열(index 0)의 중복을 제외한 값의 개수 추출
unique_count = df.iloc[:, 0].nunique()

print(f"1열의 중복 제외 데이터 개수: {unique_count}개")