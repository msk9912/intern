# -*- coding: utf-8 -*-
"""
Created on Fri Feb 13 15:29:50 2026

@author: rladb
"""

import pandas as pd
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
b_mapping = df_b.set_index(df_b.columns[0])[df_b.columns[14]].to_dict()

# 데이터를 담을 리스트
data_list = []

# 3. 데이터 순회하며 연도별 키워드 추출
for _, row in df_a.iterrows():
    # E열(index 4)에서 연도 추출
    raw_date = str(row.iloc[4]) if pd.notnull(row.iloc[4]) else ""
    year = raw_date[:4]
    
    if not year.isdigit(): continue # 연도 데이터가 이상한 경우 패스

    # P열(index 15) 확인
    p_val = str(row.iloc[15]).lower() if pd.notnull(row.iloc[15]) else ""
    found = [k for k in target_keywords if k.lower() in p_val]
    
    if not found:
        # 파일 B 확인
        id_val = row.iloc[0]
        if id_val in b_mapping:
            o_val = str(b_mapping[id_val]).lower() if pd.notnull(b_mapping[id_val]) else ""
            found = [k for k in target_keywords if k.lower() in o_val]
    
    # 발견된 키워드들을 연도와 함께 저장
    for k in found:
        data_list.append({'Year': year, 'Keyword': k})

# 4. 데이터프레임 변환 및 교차표(Crosstab) 생성
df_results = pd.DataFrame(data_list)
# 연도별로 각 키워드가 몇 번 나왔는지 표로 만듭니다.
cross_tab = pd.crosstab(df_results['Year'], df_results['Keyword'])

# 5. ⭐ 핵심: 비율(100%)로 변환
# 각 행(연도)의 합계로 나누어 비율을 구합니다.
cross_tab_prop = cross_tab.div(cross_tab.sum(axis=1), axis=0) * 100

# 6. 시각화
plt.rcParams['font.family'] = 'Malgun Gothic'
ax = cross_tab_prop.plot(kind='bar', stacked=True, figsize=(12, 7), colormap='flare', width=0.8)

plt.title('ICU(Percent)', fontsize=16)
plt.xlabel('Year', fontsize=12)
plt.ylabel('Percent(%)', fontsize=12)
plt.legend(title='Keywords', bbox_to_anchor=(1.05, 1), loc='upper left')
plt.xticks(rotation=0)

# 막대 안에 퍼센트 숫자 표시 (선택 사항)
for p in ax.patches:
    width, height = p.get_width(), p.get_height()
    if height > 5: # 비중이 5% 이상일 때만 표시
        x, y = p.get_xy() 
        ax.text(x+width/2, y+height/2, f'{height:.1f}%', ha='center', va='center', fontsize=10, color='white', fontweight='bold')

plt.tight_layout()
plt.show()