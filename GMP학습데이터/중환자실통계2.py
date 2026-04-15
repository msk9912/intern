# -*- coding: utf-8 -*-
"""
Created on Fri Feb 13 15:43:58 2026

@author: rladb
"""

import pandas as pd
from collections import Counter
import matplotlib.pyplot as plt
import seaborn as sns
import re

# 1. 파일 불러오기
df_a = pd.read_csv('C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/학습데이터/filtered.csv', encoding='utf-8-sig')

# 파일 B (Excel): 1열(ID), O열(15번째 열)
# pip install openpyxl 이 설치되어 있어야 합니다.
df_b = pd.read_excel('C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/AI 명세서_학습데이터/명단_필터링.xlsx')


# 2. 키워드 및 순서 설정 (요청하신 순서 고정)
fixed_order = ['EICU', 'SICU', 'NSICU', 'MICU']

# 파일 B 매핑
b_mapping = df_b.set_index(df_b.columns[0])[df_b.columns[14]].to_dict()

all_found_keywords = []

# 3. 데이터 순회 (행당 1개 카운트 + 정밀 매칭)
for _, row in df_a.iterrows():
    found_key = None
    p_val = str(row.iloc[15]).upper() if pd.notnull(row.iloc[15]) else ""
    
    # 단어 경계(\b)를 사용하여 NSICU 안에 포함된 SICU는 무시
    for k in fixed_order:
        if re.search(rf'\b{k}\b', p_val):
            found_key = k
            break
            
    if not found_key:
        id_val = row.iloc[0]
        if id_val in b_mapping:
            o_val = str(b_mapping[id_val]).upper() if pd.notnull(b_mapping[id_val]) else ""
            for k in fixed_order:
                if re.search(rf'\b{k}\b', o_val):
                    found_key = k
                    break

    if found_key:
        all_found_keywords.append(found_key)

# 4. 집계 및 출력
keyword_counts = Counter(all_found_keywords)
total_sum = len(all_found_keywords)

print("=" * 45)
print(f"       [ ICU 부서별 분석 결과 (정밀 검사) ]")
print("=" * 45)
# 리스트 순서대로 출력
for keyword in fixed_order:
    count = keyword_counts[keyword]
    print(f"{keyword:12}{count:>4}")


print(f"SUM         {total_sum} ")
print("=" * 45)

# 5. 시각화 (순서 고정 및 색감 적용)
plt.figure(figsize=(10, 6))
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

# 고정된 순서로 데이터프레임 생성
plot_df = pd.DataFrame([{'ICU': k, 'Count': keyword_counts[k]} for k in fixed_order])

# order=fixed_order 옵션을 주어 X축 순서를 강제 지정합니다.
sns.barplot(data=plot_df, x='ICU', y='Count', palette='Set2', edgecolor='gray', order=fixed_order)



plt.title('ICU')
plt.show()