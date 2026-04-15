# -*- coding: utf-8 -*-
"""
Created on Fri Feb 13 13:12:16 2026

@author: rladb
"""

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# 1. 파일 불러오기
df_case = pd.read_csv('C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/학습데이터/case_filtered.csv', encoding='utf-8-sig')
df_control = pd.read_csv('C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/학습데이터/control_filtered.csv', encoding='utf-8-sig')

# 2. 나이 데이터 추출 및 숫자 변환 (4번째 열 = index 3)
# 만약 아까처럼 index 2(3번째 열)라면 숫자를 2로 수정하세요!
case_age = pd.to_numeric(df_case.iloc[:, 2], errors='coerce').dropna()
control_age = pd.to_numeric(df_control.iloc[:, 2], errors='coerce').dropna()

# 3. 데이터 합치기
case_df = pd.DataFrame({'Age': case_age, 'Group': 'Case'})
control_df = pd.DataFrame({'Age': control_age, 'Group': 'Control'})
combined_df = pd.concat([case_df, control_df])

# 4. 시각화
plt.figure(figsize=(10, 6))

# 한글 설정
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

# histplot의 multiple='stack' 옵션이 Case 위에 Control을 쌓아줍니다.
sns.histplot(data=combined_df, x='Age', hue='Group', 
             hue_order=['Control', 'Case'],
             bins=15,             # 막대 개수 (원하시는 대로 조절 가능)
             multiple='stack',    # 위로 쌓기
             palette='coolwarm',  # 색상 테마
             edgecolor='white')   # 막대 구분선

plt.title('Age', fontsize=15)
plt.xlabel('Age', fontsize=12)
plt.ylabel('Count', fontsize=12)

# X축 글자 똑바로 세우기
plt.xticks(rotation=0)

plt.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.show()

# --- 기술 통계 출력 ---
print("--- Case군 나이 요약 ---")
print(case_age.describe())
print("\n--- Control군 나이 요약 ---")
print(control_age.describe())