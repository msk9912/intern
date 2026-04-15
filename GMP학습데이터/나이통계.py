# -*- coding: utf-8 -*-
"""
Created on Thu Feb 12 17:02:07 2026

@author: rladb
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# 1. Load File
df = pd.read_csv('C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/학습데이터/filtered.csv', encoding='utf-8-sig')

# 2. Extract Age Data (3rd Column)
age_data = pd.to_numeric(df.iloc[:, 2], errors='coerce').dropna()

# --- [추가된 부분: 기술 통계 출력] ---
print("--- Descriptive Statistics for Age ---")
# describe()가 count, mean, std, min, 25%, 50%, 75%, max를 모두 보여줍니다.
print(age_data.describe()) 
print("-" * 40)
# ---------------------------------------

# 3. Visualization Setup
plt.figure(figsize=(12, 5))

# (1) Histogram: Distribution of Age
plt.subplot(1, 2, 1)
sns.histplot(age_data, bins=15, color='skyblue')
plt.title('Age')
plt.xlabel('Age')
plt.ylabel('Count')


plt.tight_layout()
plt.show()