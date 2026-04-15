# -*- coding: utf-8 -*-
"""
Created on Fri Feb 13 11:31:45 2026

@author: rladb
"""

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# 한글 깨짐 방지 설정 (Windows용)
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

# 1. CSV 파일 불러오기
# 한글이 포함된 경우 encoding='cp949' 또는 'utf-8-sig'를 추가하면 안전합니다.
df_case = pd.read_csv('C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/학습데이터/case_filtered.csv', encoding='utf-8-sig')
df_control = pd.read_csv('C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/학습데이터/control_filtered.csv', encoding='utf-8-sig')

# 2. 4번째 열(인덱스 3) 데이터 추출
# 컬럼명이 무엇이든 상관없이 위치(4번째)로 가져옵니다.
case_gender = df_case.iloc[:, 3].dropna().reset_index(drop=True)
control_gender = df_control.iloc[:, 3].dropna().reset_index(drop=True)

# 3. 그래프를 그리기 위한 데이터프레임 재구성
case_df = pd.DataFrame({'성별': case_gender, 'Group': 'Case'})
control_df = pd.DataFrame({'성별': control_gender, 'Group': 'Control'})

combined_df = pd.concat([case_df, control_df])

# 4. 그래프 그리기
plt.figure(figsize=(9, 6))
sns.countplot(data=combined_df, x='성별', hue='Group', palette='pastel')

plt.title('Gender')
plt.xlabel('Gender')
plt.ylabel('Count')
plt.grid(axis='y', linestyle='--', alpha=0.7)

plt.show()