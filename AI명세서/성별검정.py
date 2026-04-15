# -*- coding: utf-8 -*-
"""
Created on Tue Jan 27 16:18:11 2026

@author: 1
"""

import pandas as pd
import os
import re
from scipy import stats

# --- 1. 환경 설정 (수정 필수) ---
ID_COL_IDX = 0      # 환자번호 열 번호 (예: A열)
GENDER_COL_IDX = 4  # 성별 정보가 있는 열 번호 (예: C열)

# 세트 1 (엑셀1 - 폴더1들)
set1_excel = 'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/2023-2024 ICU 명단(필터링).xlsx'
set1_case_folders = ['C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/23_24년case']
set1_control_folders = ['C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/23_24년control']

# 세트 2 (엑셀2 - 폴더2들)
set2_excel = 'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/ICU명단(2025.05까지)필터링.xls'
set2_case_folders = ['C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년case']
set2_control_folders = ['C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년control']


def get_gender_from_set(excel_path, folders, id_idx, gender_idx):
    master_df = pd.read_excel(excel_path, header=0)
    master_df.iloc[:, id_idx] = master_df.iloc[:, id_idx].astype(str).str.strip()
    
    id_col_name = master_df.columns[id_idx]
    master_df = master_df.set_index(id_col_name)
    
    collected_genders = []
    for folder in folders:
        if not os.path.exists(folder): continue
        for file in os.listdir(folder):
            if file.endswith(('.xlsx', '.xls')):
                file_id = re.sub(r'[^0-9]', '', file)
                try:
                    target_row = master_df.loc[file_id]
                    # 인덱스 제외 후 위치 계산
                    gender = target_row.values[gender_idx - 1 if gender_idx > id_idx else gender_idx]
                    collected_genders.append(gender)
                except KeyError:
                    pass 
    return collected_genders

# --- 2. 데이터 수집 ---
case_genders = get_gender_from_set(set1_excel, set1_case_folders, ID_COL_IDX, GENDER_COL_IDX)
case_genders += get_gender_from_set(set2_excel, set2_case_folders, ID_COL_IDX, GENDER_COL_IDX)

control_genders = get_gender_from_set(set1_excel, set1_control_folders, ID_COL_IDX, GENDER_COL_IDX)
control_genders += get_gender_from_set(set2_excel, set2_control_folders, ID_COL_IDX, GENDER_COL_IDX)

# --- 3. 카이제곱 분석 ---
# 데이터프레임 생성
df_gender = pd.concat([
    pd.DataFrame({'gender': case_genders, 'group': 'Case'}),
    pd.DataFrame({'gender': control_genders, 'group': 'Control'})
]).dropna()

# 교차표 생성 (성별 vs 발생여부)
cross_tab = pd.crosstab(df_gender['gender'], df_gender['group'])

# 카이제곱 검정
chi2, p_val, dof, expected = stats.chi2_contingency(cross_tab)

# 유의수준 설정
alpha = 0.05

print("\n" + "="*60)
print(f"           성별(Gender) 카이제곱 가설 검정 결과")
print("="*60)
print("[성별 빈도 교차표]")
print(cross_tab)
print("-" * 60)
print(f" - 카이제곱 통계량(Chi2): {chi2:.4f}")
print(f" - p-value (상세): {p_val:.20f}")

# 가설 검정 결론 도출
if p_val < alpha:
    print(f"\n 👉 결과: p-value < {alpha} 이므로 귀무가설(H0)을 기각하고 대립가설(H1)을 채택함.")
    print(f"    따라서 두 그룹 간 성별 분포는 통계적으로 유의미한 차이가 있음.")
else:
    print(f"\n 👉 결과: p-value >= {alpha} 이므로 귀무가설(H0)을 채택함.")
    print(f"    따라서 두 그룹 간 성별 분포는 통계적으로 유의미한 차이가 없음.")
print("="*60)