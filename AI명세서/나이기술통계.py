# -*- coding: utf-8 -*-
"""
Created on Thu Jan 15 17:28:42 2026

@author: 1
"""


import pandas as pd
# import os

# ======================
# 설정값
# ======================


df1 = pd.read_excel("C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/2023-2024 ICU 명단(필터링).xlsx")
df2 = pd.read_excel("C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/ICU명단(2025.05까지)필터링.xls")



import matplotlib.pyplot as plt

# 1~2. 데이터 로드 및 숫자 변환
data1 = pd.to_numeric(df1.iloc[4:, 3], errors='coerce')
data2 = pd.to_numeric(df2.iloc[4:, 3], errors='coerce')

# 3. 데이터 합치기
combined_data = pd.concat([data1, data2], axis=0)

# 4. 결측치 제거 및 '10대' 데이터 필터링 (필수!)
# 10세 이상 20세 미만 데이터를 명시적으로 제외합니다.
combined_data = combined_data.dropna()


# 5. 기술통계 출력
print("=== 합쳐진 데이터 기술통계 (10대 제외) ===")
print(combined_data.describe().round(0))

# 6. 히스토그램 시각화
plt.figure(figsize=(10, 6))
# bins를 10 단위로 고정하면 연령대 분포를 보기 더 좋습니다.
# 예: 0, 10, 20, 30... 단위로 막대가 끊김
bin_range = range(0, int(combined_data.max()) + 10, 10)

combined_data.hist(bins=bin_range, edgecolor='black', color='skyblue')

plt.title("Combined Age Distribution (Excluding 10s)")
plt.xlabel("Age")
plt.ylabel("Count") # 주석 해제하여 가독성 높임
plt.xticks(bin_range) # X축 눈금을 10단위로 표시
plt.grid(axis='y', alpha=0.3)
plt.show()