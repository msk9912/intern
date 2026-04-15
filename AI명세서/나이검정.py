# -*- coding: utf-8 -*-
"""
Created on Tue Jan 27 15:23:30 2026

@author: 1
"""

import pandas as pd
import os
import re
from scipy import stats

# --- 1. 환경 설정 (수정 필수) ---

# [매칭 정보] A열은 0번, B열은 1번, C열은 2번입니다.
ID_COL_IDX = 0   # 환자번호가 있는 열 번호 (예: A열)
AGE_COL_IDX = 3  # 나이 정보가 있는 열 번호 (예: B열)

# 세트 1 (엑셀1 - 폴더1들)
set1_excel = 'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/2023-2024 ICU 명단(필터링).xlsx'
set1_case_folders = ['C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/23_24년case']
set1_control_folders = ['C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/23_24년control']

# 세트 2 (엑셀2 - 폴더2들)
set2_excel = 'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/ICU명단(2025.05까지)필터링.xls'
set2_case_folders = ['C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년case']
set2_control_folders = ['C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년control']


def get_age_from_set(excel_path, folders, id_idx, age_idx):
    """엑셀의 열 번호를 이용해 데이터를 수집"""
    # 엑셀 로드 (header=0은 첫 줄이 제목이라는 뜻)
    master_df = pd.read_excel(excel_path, header=0)
    
    # ID 열을 문자열로 변환하여 매칭 준비
    master_df.iloc[:, id_idx] = master_df.iloc[:, id_idx].astype(str).str.strip()
    
    # ID 열을 인덱스로 설정
    id_col_name = master_df.columns[id_idx]
    master_df = master_df.set_index(id_col_name)
    
    collected_ages = []
    for folder in folders:
        if not os.path.exists(folder): continue
        for file in os.listdir(folder):
            if file.endswith(('.xlsx', '.xls')):
                # 파일명에서 숫자만 추출
                file_id = re.sub(r'[^0-9]', '', file)
                
                try:
                    # 인덱스(file_id)로 행을 찾고, 그 행의 age_idx번째 값을 가져옴
                    # (위에서 id열을 인덱스로 뺏으므로, 나머지 열들 중에서 순서를 따짐)
                    # 안전하게 iloc 대신 컬럼 위치를 직접 지정
                    target_row = master_df.loc[file_id]
                    # iloc[age_idx - 1]인 이유는 ID열이 인덱스로 빠졌기 때문입니다.
                    # 하지만 더 안전하게 하기 위해 아래 방식을 사용합니다.
                    age = target_row.values[age_idx - 1 if age_idx > id_idx else age_idx]
                    collected_ages.append(float(age))
                except KeyError:
                    print(f"경고: {file_id}를 {excel_path}에서 찾을 수 없습니다.")
                except Exception as e:
                    print(f"오류 발생 ({file}): {e}")
                    
    return collected_ages

# --- 2. 데이터 수집 실행 ---
case_ages = []
case_ages += get_age_from_set(set1_excel, set1_case_folders, ID_COL_IDX, AGE_COL_IDX)
case_ages += get_age_from_set(set2_excel, set2_case_folders, ID_COL_IDX, AGE_COL_IDX)

control_ages = []
control_ages += get_age_from_set(set1_excel, set1_control_folders, ID_COL_IDX, AGE_COL_IDX)
control_ages += get_age_from_set(set2_excel, set2_control_folders, ID_COL_IDX, AGE_COL_IDX)

# 결측치 제거
case_ages = pd.Series(case_ages).dropna()
control_ages = pd.Series(control_ages).dropna()

# --- 3. 통계 분석 및 출력 ---
print(f"\n데이터 로드 완료 - Case: {len(case_ages)}명 / Control: {len(control_ages)}명")

# [1] T-test (평균 나이 비교)
t_stat, p_t = stats.ttest_ind(case_ages, control_ages, equal_var=False)

# [2] Chi-square (연령대 분포 비교)
df_all = pd.concat([
    pd.DataFrame({'age': case_ages, 'group': 'Case'}),
    pd.DataFrame({'age': control_ages, 'group': 'Control'})
])
bins = range(0, 110, 10)
labels = [f'{i}대' for i in range(0, 100, 10)]
df_all['age_group'] = pd.cut(df_all['age'], bins=bins, labels=labels, right=False)
ct = pd.crosstab(df_all['age_group'], df_all['group'])
chi2, p_chi, dof, expected = stats.chi2_contingency(ct)

# --- 결과 리포트 출력 ---
alpha = 0.05
print("\n" + "="*60)
print("             나이(Age) 가설 검정 리포트")
print("="*60)

# T-test 결과
print(f"[1] 독립표본 T-test (평균 비교)")
print(f" - Case 평균: {case_ages.mean():.2f}세 / Control 평균: {control_ages.mean():.2f}세")
print(f" - p-value: {p_t:.20f}")

if p_t < alpha:
    print(f" 👉 결과: p-value < {alpha} 이므로 귀무가설(H0)을 기각하고 대립가설(H1)을 채택함.")
    print(f"    따라서 두 그룹 간 나이 평균은 통계적으로 유의미한 차이가 있음.")
else:
    print(f" 👉 결과: p-value >= {alpha} 이므로 귀무가설(H0)을 채택함.")
    print(f"    따라서 두 그룹 간 나이 평균은 통계적으로 유의미한 차이가 없음.")

print("-" * 60)

# Chi-square 결과
print(f"[2] 카이제곱 검정 (연령대 분포 비교)")
print(f" - 카이제곱 통계량(Chi2): {chi2:.4f}")
print(f" - p-value: {p_chi:.20f}")

if p_chi < alpha:
    print(f" 👉 결과: p-value < {alpha} 이므로 귀무가설(H0)을 기각하고 대립가설(H1)을 채택함.")
    print(f"    따라서 두 그룹 간 연령대 분포는 통계적으로 유의미한 차이가 있음.")
else:
    print(f" 👉 결과: p-value >= {alpha} 이므로 귀무가설(H0)을 채택함.")
    print(f"    따라서 두 그룹 간 연령대 분포는 통계적으로 유의미한 차이가 없음.")

print("="*60)