# -*- coding: utf-8 -*-
"""
Created on Fri Jan 16 13:56:42 2026

@author: 1
"""



import pandas as pd
import matplotlib.pyplot as plt


df1 = pd.read_excel("C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/2023-2024 ICU 명단(필터링).xlsx")
df2 = pd.read_excel("C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/ICU명단(2025.05까지)필터링.xls")


data1 = pd.to_numeric(df1.iloc[4:, 10], errors='coerce')
data2 = pd.to_numeric(df2.iloc[4:, 10], errors='coerce')



# 3. 두 데이터 합치기 (수직으로 이어 붙이기)
combined_data = pd.concat([data1, data2], axis=0)

# 4. 결측치(NaN) 제거 (통계 정확도를 위해 권장)
combined_data = combined_data.dropna()


print(combined_data)
combined_data.to_excel("C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/ICU재원일수.xlsx")

# 5. 합쳐진 데이터의 기술통계 출력
print("=== 합쳐진 데이터 기술통계 ===")
print(combined_data.describe().round(2))


# 1. 한글 깨짐 방지 (윈도우 기준)
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

# 2. 그래프 크기 설정
plt.figure(figsize=(7, 10))


combined_data.hist(bins=range(0, 70, 10),
                   color='#5DADE2',    # 세련된 블루
                   edgecolor='white',)
plt.title("ICU재원일수 인원 분포")
plt.xlabel("ICU재원일수")
plt.ylabel("인원 수")
plt.show()
