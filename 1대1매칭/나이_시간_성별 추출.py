# -*- coding: utf-8 -*-
"""
Created on Wed Jan  7 13:04:44 2026

@author: 1
"""


import os
import pandas as pd
import re
from datetime import datetime

input_dir = "C:/Users/1/Desktop/2025 심정지 예측 모델/데이터병합/데이터추출나이포함"           # 원본 엑셀 파일이 있는 폴더


# 숫자 기준 정렬 함수
def numeric_sort(value):
    # 파일 이름에서 숫자만 추출
    num = re.findall(r'\d+', value)
    return int(num[0]) if num else float('inf')  # 숫자가 없으면 마지막으로


# 파일 목록 가져와서 숫자 기준 정렬
files = sorted(os.listdir(input_dir), key=numeric_sort)

input_file = "C:/Users/1/Desktop/2025 심정지 예측 모델/Intern_7th/patient_info_2025.xlsx"
df2 = pd.read_excel(input_file, header=0)


df_new = pd.DataFrame(columns=["Enrollment", "Age Group", "Sex", "LOS"])

# -----------------------------
# 엑셀 파일 반복
# -----------------------------
for file in files:
    if not file.endswith(".xlsx"):
        continue
    
    file_path = os.path.join(input_dir, file)
    
    print(file_path)

    
    # 파일 번호 추출 (파일 이름 숫자->환자번호)
    patient_number = numeric_sort(file)
    print(patient_number)
    
    
    # 엑셀 파일 읽기, 첫 행(1행)을 헤더로 지정
    df = pd.read_excel(file_path, header=0)
    
    # 특정 헤더("헤더이름") 열에서 첫 번째 데이터 값(엑셀 2행,나이) 가져오기
    # iloc[0] = pandas 기준 첫 행 (헤더 아래 첫 번째 데이터 행)
    patient_age = df.loc[df.index[0], "Age"]
    patient_age_group = patient_age // 10 * 10
    print(patient_age_group)
    
    
    # pandas는 0부터 시작하는 인덱스를 사용
    # 엑셀 기준 2행(데이터 첫 행) → pandas index 0
    # 엑셀 기준 13행 → pandas index 11
    # 엑셀 기준 4열 → pandas index 3
    patient_gender = df2.iloc[patient_number-1, 3]
    
    print(patient_gender)
    
    
    start_date = df.iloc[0, 2]
    start_time = df.iloc[0, 3]
    print(start_date)
    print(start_time)
    
    last_index = df.shape[0] - 1  # pandas index 기준 마지막 행
    
    end_date = df.iloc[last_index, 2]
    end_time = df.iloc[last_index, 3]
    print(end_date)
    print(end_time)
    
    
    # 시작 날짜와 시간 (문자열)
    start_str = start_date + " " + start_time
    
    # 끝나는 날짜와 시간 (문자열)
    end_str = end_date + " " + end_time
    
    # 문자열 → datetime 객체로 변환
    start_dt = datetime.strptime(start_str, "%Y-%m-%d %H:%M")
    end_dt = datetime.strptime(end_str, "%Y-%m-%d %H:%M")
    
    # 경과 시간 계산
    elapsed = end_dt - start_dt
    
    # 총 시간을 정수로 계산 (소수점 버림)
    patient_time = int(elapsed.total_seconds() / 3600)
    print("총 시간(정수):", patient_time)
    
    # 새 행 데이터 (리스트 또는 딕셔너리)
    new_row = {"Enrollment": patient_number, "Age Group": patient_age_group, "Sex": patient_gender, "LOS": patient_time}
    

    # DataFrame에 추가
    df_new = pd.concat([df_new, pd.DataFrame([new_row])], ignore_index=True)

print(df_new)


# 저장
df_new.to_excel("C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭/정보추출.xlsx", index=False)