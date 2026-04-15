# -*- coding: utf-8 -*-
"""
Created on Thu Jan 15 18:05:42 2026

@author: 1
"""

import pandas as pd
import matplotlib.pyplot as plt


df1 = pd.read_excel("C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/2023-2024 ICU 명단(필터링).xlsx")
df2 = pd.read_excel("C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/ICU명단(2025.05까지)필터링.xls")


data1 = pd.to_numeric(df1.iloc[4:, 3], errors='coerce')
data2 = pd.to_numeric(df2.iloc[4:, 3], errors='coerce')


# 3. 두 데이터 합치기 (수직으로 이어 붙이기)
combined_data = pd.concat([data1, data2], axis=0)

# 4. 결측치(NaN) 제거 (통계 정확도를 위해 권장)
combined_data = combined_data.dropna()


# 1. 구간 설정 (0~10, 10~20, ..., 100까지)
bins = list(range(10, 120, 10))  # [0, 10, 20, ..., 100]
labels = [f'{i}대' for i in range(10, 110, 10)] # ['0대', '10대', ..., '90대']

# 2. 데이터를 구간별로 나누기
age_groups = pd.cut(combined_data, bins=bins, labels=labels, right=False)

# 3. 각 구간별 개수 세기 (빈도 출력)
age_counts = age_groups.value_counts().sort_index()

print("=== 연령대별 인원수 ===")
print(age_counts)


# 1. 한글 깨짐 방지 (윈도우 기준)
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

# 2. 그래프 크기 설정
plt.figure(figsize=(8, 6))

# 3. 히스토그램 그리기
# bins=range(0, 110, 10): 0부터 100까지 10간격으로 막대를 세움
n, bins, patches = plt.hist(combined_data.dropna(), 
                            bins=range(10, 110, 10), 
                            color='royalblue', 
                            edgecolor='white',
                            alpha=0.8)

# 4. 스타일 및 라벨링
plt.title('연령대별 인원 분포', fontsize=15)
plt.xlabel('연령', fontsize=12)
plt.ylabel('인원 수', fontsize=12)

# X축 눈금을 0, 10, 20... 100으로 고정
# plt.xticks(range(0, 111, 10))

# 5. 그리드 추가 (가로줄만 추가해서 보기 편하게)
plt.grid(axis='y', linestyle='--', alpha=0.6)

# 6. 화면 표시
plt.show()