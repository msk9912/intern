# -*- coding: utf-8 -*-
"""
Created on Thu Feb 12 17:07:14 2026

@author: rladb
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# 1. Load Data
df = pd.read_csv('C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/학습데이터/filtered.csv', encoding='utf-8-sig')
age_data = pd.to_numeric(df.iloc[:, 2], errors='coerce').dropna()

# 2. Setup Bins and Labels
bins = np.arange(10, 111, 10)
# bins가 [10, 20, 30...] 이므로 labels는 ['10대', '20대'...] 가 되도록 설정
labels = [f"{i}s" for i in bins[:-1]]

# --- [연령대별 인원수 계산 및 한글 라벨 출력] ---
# labels 파라미터를 추가하여 [10, 20) 대신 '10대'로 출력되게 합니다.
age_groups = pd.cut(age_data, bins=bins, labels=labels, right=False)
age_counts = age_groups.value_counts().sort_index()

print("--- 연령대별 인원수 통계 ---")
print(age_counts)
print("-" * 30)
# -----------------------------------------------

# 3. Visualization
plt.figure(figsize=(10, 6))

# 한글 폰트 설정 (그래프에서도 10대, 20대가 깨지지 않게 하려면 필요)
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

# 시각화 (x축 라벨이 자동으로 '10대', '20대'로 적용됩니다)
sns.countplot(x=age_groups, palette='viridis')

plt.title('Age Group', fontsize=15)
plt.xlabel('Age Group', fontsize=12)
plt.ylabel('Count', fontsize=12)
plt.grid(axis='y', linestyle='--', alpha=0.7)
plt.show()