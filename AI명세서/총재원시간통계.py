# -*- coding: utf-8 -*-
"""
Created on Fri Jan 16 13:35:16 2026

@author: 1
"""

import pandas as pd
import matplotlib.pyplot as plt


df1 = pd.read_excel("C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/2023-2024 ICU 명단.xlsx")
df2 = pd.read_excel("C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/ICU명단(2025.05까지).xls")


data1 = pd.to_numeric(df1.iloc[4:, 9], errors='coerce')
data2 = pd.to_numeric(df2.iloc[4:, 9], errors='coerce')



# 3. 두 데이터 합치기 (수직으로 이어 붙이기)
combined_data = pd.concat([data1, data2], axis=0)

# 4. 결측치(NaN) 제거 (통계 정확도를 위해 권장)
combined_data = combined_data.dropna()

print(combined_data)

# 5. 합쳐진 데이터의 기술통계 출력
print("=== 합쳐진 데이터 기술통계 ===")
print(combined_data.describe().round(2))


# 1. 한글 깨짐 방지 (윈도우 기준)
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

# 2. 그래프 크기 설정
plt.figure(figsize=(7, 10))


combined_data.hist(bins=range(0, 110, 10),
                   color='#8FBC8F',
                   edgecolor='#2F4F4F')
plt.title("총재원일수 인원 분포")
plt.xlabel("총재원일수")
plt.ylabel("인원 수")
plt.show()
