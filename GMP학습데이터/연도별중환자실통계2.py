# -*- coding: utf-8 -*-
"""
Created on Fri Feb 13 16:53:00 2026

@author: rladb
"""

import pandas as pd
from collections import Counter
import matplotlib.pyplot as plt
import seaborn as sns
import re

# 1. 파일 불러오기
df_a = pd.read_csv('C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/학습데이터/filtered2.csv', encoding='utf-8-sig')

# 파일 B (Excel): 1열(ID), O열(15번째 열)
# pip install openpyxl 이 설치되어 있어야 합니다.
df_b = pd.read_excel('C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/AI 명세서_학습데이터/명단_필터링.xlsx')


# 2. 설정 (분석 연도 및 키워드 순서 고정)
target_year = '2022'  # 분석하고 싶은 연도
fixed_order = ['EICU', 'SICU', 'NSICU', 'MICU']

# 파일 B 매핑
b_mapping = df_b.set_index(df_b.columns[0])[df_b.columns[14]].to_dict()

year_found_keywords = []

# 3. 데이터 순회 및 필터링
for _, row in df_a.iterrows():
    raw_date = str(row.iloc[4]) if pd.notnull(row.iloc[4]) else ""
    year = raw_date[:4]
    
    if year == target_year:
        found_key = None
        p_val = str(row.iloc[15]).upper() if pd.notnull(row.iloc[15]) else ""
        
        # NSICU를 SICU로 오인하지 않도록 정규표현식(\b) 사용
        # 검사는 fixed_order와 상관없이 긴 단어부터 체크하는 것이 안전하지만, 
        # \b를 쓰면 순서 상관없이 정확히 매칭됩니다.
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
            year_found_keywords.append(found_key)

# 4. 집계
keyword_counts = Counter(year_found_keywords)
total_sum = len(year_found_keywords)

# 5. 콘솔 출력 (요청하신 순서대로)
print("=" * 45)
print(f"    📊 [{target_year}년] ICU 부서별 정밀 분석 결과")
print("=" * 45)
if total_sum > 0:
    for keyword in fixed_order:
        count = keyword_counts[keyword]
        percent = (count / total_sum * 100) if total_sum > 0 else 0
        print(f"{keyword:12}{count:>4}")
    
    
    print(f"SUM         {total_sum} ")
    
else:
    print(f" ❌ {target_year}년에 해당하는 데이터가 없습니다.")
print("=" * 45)

# 6. 시각화 (X축 순서 고정)
if total_sum > 0:
    plt.figure(figsize=(9, 6))
    plt.rcParams['font.family'] = 'Malgun Gothic'
    plt.rcParams['axes.unicode_minus'] = False
    
    # 순서를 강제로 고정하여 데이터프레임 생성
    plot_df = pd.DataFrame([{'Dept': k, 'Count': keyword_counts[k]} for k in fixed_order])
    
    # order 매개변수를 사용하여 그래프 순서 확정
    sns.barplot(data=plot_df, x='Dept', y='Count', palette='Set2', edgecolor='gray', order=fixed_order)
    

        
    plt.title(f'{target_year} ICU', fontsize=14)
    plt.xlabel('ICU')
    plt.ylabel('Count')
    plt.tight_layout()
    plt.show()