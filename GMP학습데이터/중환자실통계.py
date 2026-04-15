# -*- coding: utf-8 -*-
"""
Created on Fri Feb 13 14:25:59 2026

@author: rladb
"""

import pandas as pd
from collections import Counter
import matplotlib.pyplot as plt
import seaborn as sns

# 1. 파일 불러오기
# 파일 A (CSV): 1열(ID), P열(16번째 열)
df_a = pd.read_csv('C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/학습데이터/filtered.csv', encoding='utf-8-sig')

# 파일 B (Excel): 1열(ID), O열(15번째 열)
# pip install openpyxl 이 설치되어 있어야 합니다.
df_b = pd.read_excel('C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/AI 명세서_학습데이터/명단_필터링.xlsx')

# 찾고자 하는 키워드 리스트
target_keywords = ['EICU', 'SICU', 'NSICU', 'MICU']
# 파일 B 매핑 (1열 ID : 15번째 열 O열)
b_mapping = df_b.set_index(df_b.columns[0])[df_b.columns[14]].to_dict()

all_found_keywords = []

# 3. 데이터 순회하며 키워드 추출
for _, row in df_a.iterrows():
    p_val = str(row.iloc[15]).lower() if pd.notnull(row.iloc[15]) else ""
    
    # 파일 A에서 찾기 (대소문자 무시)
    found_in_a = [k for k in target_keywords if k.lower() in p_val]
    
    if found_in_a:
        all_found_keywords.extend(found_in_a)
    else:
        # P열에 없으면 파일 B의 O열 확인
        id_val = row.iloc[0]
        if id_val in b_mapping:
            o_val = str(b_mapping[id_val]).lower() if pd.notnull(b_mapping[id_val]) else ""
            found_in_b = [k for k in target_keywords if k.lower() in o_val]
            all_found_keywords.extend(found_in_b)

# 4. 집계
keyword_counts = Counter(all_found_keywords)
total_sum = sum(keyword_counts.values())  # ⭐ 전체 합계 계산

# 5. 콘솔창 출력
print("=" * 35)
print("     [ 키워드 분석 결과 보고 ]")
print("=" * 35)
for keyword in target_keywords:
    print(f" ▶ {keyword:12} : {keyword_counts[keyword]:>4} 개")

print("-" * 35)
print(f" 🔥 TOTAL SUM      : {total_sum:>4} 개") # ⭐ 총합 출력
print("=" * 35)

# 6. 시각화 (선택 사항)
plt.figure(figsize=(8, 5))
plt.rcParams['font.family'] = 'Malgun Gothic'
count_df = pd.DataFrame(keyword_counts.items(), columns=['ICU', 'Count']).sort_values(by='Count', ascending=False)
sns.barplot(data=count_df, x='ICU', y='Count', palette='flare')
plt.title('ICU')
plt.show()