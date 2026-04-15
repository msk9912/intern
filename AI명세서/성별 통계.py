# -*- coding: utf-8 -*-
"""
Created on Fri Jan 16 11:38:12 2026

@author: 1
"""


import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


df1 = pd.read_excel("C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/2023-2024 ICU 명단(필터링).xlsx")
df2 = pd.read_excel("C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/ICU명단(2025.05까지)필터링.xls")


# 2. 데이터 합치기 (위아래로 이어 붙이기)
# ignore_index=True는 기존 인덱스를 무시하고 새로 번호를 매깁니다.
combined_df = pd.concat([df1.iloc[4:, [4]], df2.iloc[4:, [4]]], ignore_index=True)


# combined_df는 이제 '성별' 컬럼 이름을 가진 데이터프레임입니다.
# 만약 컬럼 이름이 인덱스 번호(3)로 되어 있다면 아래처럼 이름을 지정해 주세요.
combined_df.columns = ['성별']

# --- [안전한 필터링 버전] ---

# 1. 아예 비어있는 칸(NaN)만 제거
combined_df = combined_df.dropna(subset=['성별'])

# 2. 혹시 모르니 모든 데이터를 문자열로 바꾸고 앞뒤 공백 제거
combined_df['성별'] = combined_df['성별'].astype(str).str.strip()

# 3. (임시 주석 처리) 확실하지 않은 값으로 거르지 말고, 
# 데이터가 너무 많다면 여기서 '0'이나 '빈 문자열'만 제외해봅시다.
combined_df = combined_df[combined_df['성별'] != '']
combined_df = combined_df[combined_df['성별'] != 'nan'] # dropna로 안 걸러지는 경우 대비

# --------------------------

print(f"필터링 후 남은 인원: {len(combined_df)}명")
print("실제 데이터 샘플:", combined_df['성별'].unique())

# --- [추가된 부분: 성별 인원 콘솔 출력] ---
print("="*30)
print("   [성별 인원 통계]   ")
print("-"*30)
# value_counts()가 각 항목의 개수를 계산해줍니다.
gender_counts = combined_df['성별'].value_counts()
print(gender_counts)
print("-"*30)
print(f"총 합계: {len(combined_df)}명")
print("="*30)
# ------------------------------------------

# 3. 한글 설정 및 그래프 그리기
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.figure(figsize=(3, 6))

# combined_df를 사용하여 그래프 생성
sns.countplot(data=combined_df, x='성별', palette='Set2')

plt.title('전체 데이터 성별 분포', fontsize=15)
plt.xlabel('성별')
plt.ylabel('인원 수')

plt.show()