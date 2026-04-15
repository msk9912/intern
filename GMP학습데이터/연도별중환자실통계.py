# -*- coding: utf-8 -*-
"""
Created on Fri Feb 13 14:53:28 2026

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
target_year = '2022'  # 👈 분석하고 싶은 연도를 여기에 입력하세요!


# 파일 B 매핑 (1열 ID : 15번째 열 O열)
b_mapping = df_b.set_index(df_b.columns[0])[df_b.columns[14]].to_dict()

year_keywords = [] # 특정 연도의 키워드들을 담을 리스트

# 3. 데이터 순회하며 필터링 및 추출
for _, row in df_a.iterrows():
    # E열(index 4)에서 연도 추출
    raw_date = str(row.iloc[4]) if pd.notnull(row.iloc[4]) else ""
    year = raw_date[:4]
    
    # ❗ 지정한 연도와 일치하는 행만 분석
    if year == target_year:
        # P열(index 15) 확인
        p_val = str(row.iloc[15]).lower() if pd.notnull(row.iloc[15]) else ""
        
        # 파일 A에서 키워드 찾기
        found = [k for k in target_keywords if k.lower() in p_val]
        
        if not found:
            # P열에 없으면 파일 B의 O열 확인
            id_val = row.iloc[0]
            if id_val in b_mapping:
                o_val = str(b_mapping[id_val]).lower() if pd.notnull(b_mapping[id_val]) else ""
                found = [k for k in target_keywords if k.lower() in o_val]
        
        # 찾은 키워드 저장
        year_keywords.extend(found)

# 4. 집계 및 총합
keyword_counts = Counter(year_keywords)
total_sum = sum(keyword_counts.values())

# 5. 콘솔 출력
print("=" * 40)
print(f"   📊 [{target_year}년] 키워드 분포 분석 결과")
print("=" * 40)
if total_sum > 0:
    for keyword in target_keywords:
        count = keyword_counts[keyword]
        percent = (count / total_sum) * 100
        print(f"{keyword:12}{count:>4}")
    print(f"SUM         {total_sum} ")
else:
    print(f" ❌ {target_year}년에 해당하는 키워드 데이터가 없습니다.")
print("=" * 40)

# 6. 시각화
if total_sum > 0:
    plt.figure(figsize=(9, 6))
    plt.rcParams['font.family'] = 'Malgun Gothic'
    
    # 데이터프레임 변환 (그래프용)
    plot_df = pd.DataFrame([{'Keyword': k, 'Count': keyword_counts[k]} for k in target_keywords])
    
    # 막대 그래프 그리기
    sns.barplot(data=plot_df, x='Keyword', y='Count', palette='flare')
    
    plt.title(f'{target_year} ICU', fontsize=14)
    plt.xlabel('ICU', fontsize=12)
    plt.ylabel('Count', fontsize=12)
    plt.xticks(rotation=0)
    

        
    plt.tight_layout()
    plt.show()