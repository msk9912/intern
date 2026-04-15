# -*- coding: utf-8 -*-
"""
Created on Tue Jan 20 16:58:27 2026

@author: 1
"""

import pandas as pd
import matplotlib.pyplot as plt


df1 = pd.read_excel("C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/2023-2024 ICU 명단(필터링).xlsx")
df2 = pd.read_excel("C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/ICU명단(2025.05까지)필터링.xls")


# 0번 열 변환
col0 = pd.to_numeric(df1.iloc[4:, 0], errors='coerce')
# 10번 열 변환
col10 = pd.to_numeric(df1.iloc[4:, 10], errors='coerce')

# 두 결과를 가로로 합치기 (데이터프레임 형태)
data1 = pd.concat([col0, col10], axis=1)

# 0번 열 변환
col0 = pd.to_numeric(df2.iloc[4:, 0], errors='coerce')
# 10번 열 변환
col10 = pd.to_numeric(df2.iloc[4:, 10], errors='coerce')

# 두 결과를 가로로 합치기 (데이터프레임 형태)
data2 = pd.concat([col0, col10], axis=1)

# 3. 두 데이터 합치기 (수직으로 이어 붙이기)
combined_data = pd.concat([data1, data2], axis=0)

# 4. 결측치(NaN) 제거 (통계 정확도를 위해 권장)
combined_data = combined_data.dropna()

filtered_data = combined_data.iloc[:, ]


combined_data.to_excel("C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/ICU.xlsx")

# 5. 합쳐진 데이터의 기술통계 출력
print("=== 합쳐진 데이터 기술통계 ===")
print(combined_data.describe().round(2))


