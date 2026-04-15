# -*- coding: utf-8 -*-
"""
Created on Tue Jan 20 11:43:43 2026

@author: 1
"""

import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_excel("C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/BMI추출.xlsx")

data = pd.to_numeric(df.iloc[0:, 3], errors='coerce')

print(data)

print(data.describe().round(1))


# 1. 한글 깨짐 방지 (윈도우 기준)
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

# 2. 그래프 크기 설정
plt.figure(figsize=(7, 10))


data.hist(bins=range(10, 50, 5),
                   color='#5DADE2',    # 세련된 블루
                   edgecolor='white',)
plt.title("BMI 인원 분포")
plt.xlabel("BMI")
plt.ylabel("인원 수")
plt.show()