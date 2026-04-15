# -*- coding: utf-8 -*-
"""
Created on Tue Jan 27 16:20:43 2026

@author: 1
"""

import pandas as pd
import os
import re
from scipy import stats

# --- 1. 환경 설정 ---
master_file = 'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/LOS정보.xlsx'  # 마스터 엑셀 파일 이름 하나

# 열 번호 설정 (A=0, B=1, C=2, D=3...)
SET_COL_IDX = 0  # 세트 번호(1 또는 2)가 적힌 열
ID_COL_IDX = 1   # 파일 제목(숫자)과 일치하는 ID가 적힌 열
DATA_COL_IDX = 3 # 가져오고 싶은 데이터(재실기간 등)가 적힌 열

# 폴더 설정
case_f1, control_f1 = ['C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/23_24년case'], ['C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/23_24년control'] # 세트 1용 폴더
case_f2, control_f2 = ['C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년case'], ['C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년control'] # 세트 2용 폴더

# --- 2. 데이터 로드 및 수집 함수 ---
# 마스터 엑셀을 먼저 읽어옵니다.
master_df = pd.read_excel(master_file)

def get_data_with_double_condition(folders, set_number):
    collected_data = []
    
    # 해당 세트 번호(1 또는 2)에 해당하는 행만 먼저 필터링
    set_filtered_df = master_df[master_df.iloc[:, SET_COL_IDX] == set_number].copy()
    
    # 매칭을 위해 ID열을 문자열로 변환하고 인덱스로 설정
    set_filtered_df.iloc[:, ID_COL_IDX] = set_filtered_df.iloc[:, ID_COL_IDX].astype(str).str.strip()
    set_filtered_df = set_filtered_df.set_index(set_filtered_df.columns[ID_COL_IDX])

    for folder in folders:
        if not os.path.exists(folder): continue
        for file in os.listdir(folder):
            if file.endswith(('.xlsx', '.xls')):
                # 파일명에서 숫자만 추출
                file_id = re.sub(r'[^0-9]', '', file)
                
                try:
                    # 필터링된 데이터에서 ID로 행 찾기
                    target_row = set_filtered_df.loc[file_id]
                    
                    # ID열이 인덱스로 빠졌으므로 위치 보정하여 데이터 추출
                    # 원래 4열(index 3)이었던 데이터의 위치를 찾습니다.
                    val = target_row.values[DATA_COL_IDX - 1 if DATA_COL_IDX > ID_COL_IDX else DATA_COL_IDX]
                    collected_data.append(float(val))
                except KeyError:
                    # 해당 세트 내에 ID가 없는 경우
                    pass
    return collected_data

# --- 3. 실행 ---
# 세트 1 폴더들 -> 1열이 1인 데이터에서 찾기
case_data = get_data_with_double_condition(case_f1, 1)
control_data = get_data_with_double_condition(control_f1, 1)

# 세트 2 폴더들 -> 1열이 2인 데이터에서 찾기 (기존 리스트에 추가)
case_data += get_data_with_double_condition(case_f2, 2)
control_data += get_data_with_double_condition(control_f2, 2)

# 분석용 Series 변환
case_s = pd.Series(case_data).dropna()
control_s = pd.Series(control_data).dropna()

# --- 4. 통계 분석 (T-test) ---
# 독립표본 t-검정 수행 (등분산 미가정: Welch's t-test)
t_stat, p_val = stats.ttest_ind(case_s, control_s, equal_var=False)

# 유의수준 설정
alpha = 0.05

print("\n" + "="*60)
print(f"      재실기간(LOS) 독립표본 T-test 가설 검정 결과")
print("="*60)
print(f" 데이터 수집 완료: Case {len(case_s)}명 / Control {len(control_s)}명")
print("-" * 60)
print(f" [통계량 확인]")
print(f" - Case 평균 재실일수: {case_s.mean():.2f}일")
print(f" - Control 평균 재실일수: {control_s.mean():.2f}일")
print(f" - p-value (상세): {p_val:.20f}")
print("-" * 60)

# --- 가설 검정 논리에 따른 결론 출력 ---
if p_val < alpha:
    print(f" 👉 결과: p-value < {alpha} 이므로 귀무가설(H0)을 기각하고 대립가설(H1)을 채택함.")
    print(f"    따라서 두 그룹 간 재실기간 평균은 통계적으로 유의미한 차이가 있음.")
else:
    print(f" 👉 결과: p-value >= {alpha} 이므로 귀무가설(H0)을 채택함.")
    print(f"    따라서 두 그룹 간 재실기간 평균은 통계적으로 유의미한 차이가 없음.")
print("="*60)