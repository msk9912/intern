# -*- coding: utf-8 -*-
"""
Created on Tue Jan  6 17:42:46 2026

@author: 1
"""

# 1️⃣ 라이브러리 불러오기
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# 2️⃣ 엑셀 파일 불러오기
file_path = "C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭/control정보추출.xlsx"  # 엑셀 파일 경로/이름
df = pd.read_excel(file_path)

# 3️⃣ 분석할 열 선택
column_name = "LOS"  # 히스토그램 보고 싶은 열 이름
values = df[column_name]

percentiles = np.arange(0, 1.05, 0.05)  # 0, 0.1, 0.2, ..., 1.0
deciles = values.quantile(percentiles)
print(deciles)

# 4️⃣ 기본 통계 확인 (선택)
print(values.describe())

plt.figure(figsize=(8,5))
sns.histplot(values, bins=20, kde=True, color="skyblue")

# 10% 단위 분위수에 수직선 표시
for q in deciles:
    plt.axvline(q, color='red', linestyle='--', alpha=0.5)

plt.title(f"{column_name} Histogram with Deciles")
plt.show()
