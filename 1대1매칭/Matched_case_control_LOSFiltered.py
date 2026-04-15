# -*- coding: utf-8 -*-
"""
Created on Mon Jan  5 17:08:37 2026

@author: 1
"""

import pandas as pd

# 엑셀 불러오기
df = pd.read_excel("C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭/matched_result_10%.xlsx", header=0)

filtered = df[df["Case_LOS"] >= 24]
filtered = df[df["Control_LOS"] >= 24]

print(filtered)

filtered.to_excel("C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭/matched_result_10%_LOSFiltered.xlsx", index=False)