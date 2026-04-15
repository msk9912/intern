# -*- coding: utf-8 -*-
"""
Created on Wed Jan  7 13:21:16 2026

@author: 1
"""

import pandas as pd
import matplotlib.pyplot as plt


# 2️⃣ 엑셀 파일 불러오기
file_path = "C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭/정보추출.xlsx"  # 엑셀 파일 경로/이름
df = pd.read_excel(file_path)

# 3️⃣ 분석할 열 선택
column_name = "LOS"  # 히스토그램 보고 싶은 열 이름
values = df[column_name]

plt.figure(figsize=(8,5))
plt.boxplot(values, vert=True)  # 세로형
plt.title(f"{column_name} Boxplot")
plt.ylabel(column_name)
plt.show()
