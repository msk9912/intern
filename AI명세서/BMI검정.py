# -*- coding: utf-8 -*-
"""
Created on Tue Jan 27 16:59:14 2026

@author: 1
"""

import pandas as pd
import os
import re
from scipy import stats
import numpy as np

# --- 1. 환경 설정 ---
master_file = 'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/BMI추출.xlsx'  # BMI 데이터가 저장된 마스터 파일

# 열 번호 설정 (A=0, B=1, C=2, D=3...)
SET_COL_IDX = 0   # 세트 번호(1 또는 2)가 적힌 열
ID_COL_IDX = 1    # 파일 제목(숫자)과 일치하는 ID가 적힌 열
BMI_COL_IDX = 4   # BMI 데이터가 적힌 열 (보통 세트, ID, 신장, 체중 다음인 4번 인덱스)

# 폴더 설정 (기존과 동일하게 입력하세요)
case_f1, control_f1 = ['C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/23_24년case'], ['C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/23_24년control'] # 세트 1용 폴더
case_f2, control_f2 = ['C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년case'], ['C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년control'] # 세트 2용 폴더

# --- 2. 데이터 로드 및 수집 함수 ---
master_df = pd.read_excel(master_file)

def get_bmi_data(folders, set_number):
    collected_data = []
    set_filtered_df = master_df[master_df.iloc[:, SET_COL_IDX] == set_number].copy()
    set_filtered_df.iloc[:, ID_COL_IDX] = set_filtered_df.iloc[:, ID_COL_IDX].astype(str).str.strip()
    set_filtered_df = set_filtered_df.set_index(set_filtered_df.columns[ID_COL_IDX])

    for folder in folders:
        if not os.path.exists(folder): continue
        for file in os.listdir(folder):
            if file.endswith(('.xlsx', '.xls')):
                file_id = re.sub(r'[^0-9]', '', file)
                try:
                    target_row = set_filtered_df.loc[file_id]
                    val = target_row.values[BMI_COL_IDX - 1 if BMI_COL_IDX > ID_COL_IDX else BMI_COL_IDX]
                    collected_data.append(float(val))
                except KeyError:
                    pass
    return collected_data

# --- 3. 데이터 실행 및 수집 ---
case_bmi = get_bmi_data(case_f1, 1) + get_bmi_data(case_f2, 2)
control_bmi = get_bmi_data(control_f1, 1) + get_bmi_data(control_f2, 2)

df_total = pd.concat([
    pd.DataFrame({'BMI': case_bmi, 'Group': 'Case'}),
    pd.DataFrame({'BMI': control_bmi, 'Group': 'Control'})
], ignore_index=True).dropna()

# --- 4. 통계 분석 ---

# [1] T-test (BMI 평균 비교)
case_s = df_total[df_total['Group'] == 'Case']['BMI']
control_s = df_total[df_total['Group'] == 'Control']['BMI']
t_stat, p_val_t = stats.ttest_ind(case_s, control_s, equal_var=False)

# [2] Chi-square (BMI 25 기준 비만도 분포 비교)
df_total['Obesity'] = df_total['BMI'].apply(lambda x: '비만(>=25)' if x >= 25 else '정상(<25)')
cross_tab = pd.crosstab(df_total['Obesity'], df_total['Group'])
chi2, p_val_chi, dof, expected = stats.chi2_contingency(cross_tab)

# 유의수준 설정
alpha = 0.05

# --- 5. 결과 출력 ---
print("\n" + "="*65)
print(f"               BMI(체질량지수) 가설 검정 최종 리포트")
print("="*65)
print(f" 데이터 수집 완료: Case {len(case_s)}명 / Control {len(control_s)}명")
print("-" * 65)

# [1] T-test 결과
print(f"[1] 독립표본 T-test (BMI 평균 비교)")
print(f" - Case 평균: {case_s.mean():.2f} / Control 평균: {control_s.mean():.2f}")
print(f" - p-value (상세): {p_val_t:.20f}")

if p_val_t < alpha:
    print(f" 👉 결과: p-value < {alpha} 이므로 귀무가설(H0)을 기각하고 대립가설(H1)을 채택함.")
    print(f"    따라서 두 그룹 간 BMI 평균은 통계적으로 유의미한 차이가 있음.")
else:
    print(f" 👉 결과: p-value >= {alpha} 이므로 귀무가설(H0)을 채택함.")
    print(f"    따라서 두 그룹 간 BMI 평균은 통계적으로 유의미한 차이가 없음.")

print("-" * 65)

# [2] Chi-square 결과
print(f"[2] 카이제곱 검정 (비만도 분포 비교)")
print(cross_tab)
print(f"\n - 카이제곱 통계량(Chi2): {chi2:.4f}")
print(f" - p-value (상세): {p_val_chi:.20f}")

if p_val_chi < alpha:
    print(f" 👉 결과: p-value < {alpha} 이므로 귀무가설(H0)을 기각하고 대립가설(H1)을 채택함.")
    print(f"    따라서 두 그룹 간 비만 여부 분포는 통계적으로 유의미한 차이가 있음.")
else:
    print(f" 👉 결과: p-value >= {alpha} 이므로 귀무가설(H0)을 채택함.")
    print(f"    따라서 두 그룹 간 비만 여부 분포는 통계적으로 유의미한 차이가 없음.")

print("="*65)