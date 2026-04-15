# -*- coding: utf-8 -*-
"""
Created on Fri Jan  9 12:32:41 2026

@author: 1
"""

import os
import re
import pandas as pd



# 숫자 기준 정렬 함수
def numeric_sort(value):
    # 파일 이름에서 숫자만 추출
    num = re.findall(r'\d+', value)
    return int(num[0]) if num else float('inf')  # 숫자가 없으면 마지막으로



input_dir = "C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭/Matched_case_10%"

# 파일 목록 가져와서 숫자 기준 정렬
files = sorted(os.listdir(input_dir), key=numeric_sort)



 # 5. 폴더 내 파일 탐색
for file in files:
    
    file_path = os.path.join(input_dir, file)
    
    # 파일 번호 추출 (파일 이름 숫자->환자번호)
    patient_number = numeric_sort(file)
    df = pd.read_excel(file_path, header=0)
    
    # 2. 날짜와 시간을 합쳐서 새로운 '일시' 열 만들기
    # 날짜와 시간 사이에는 공백(' ')을 하나 넣어줍니다.
    df['dateTime'] = pd.to_datetime(df['VS date'].astype(str) + ' ' + df['VS time'].astype(str))
    
    # 3. '일시'를 인덱스로 설정하고 기존 열은 정리
    df = df.set_index('dateTime').sort_index()
    
    # 4. 시작 시간부터 종료 시간까지 1분 단위로 빈 칸 만들기
    new_index = pd.date_range(start=df.index.min(), end=df.index.max(), freq='min')
    
    # 5. 재구성(reindex) 후 보간(interpolate)
    df_filled = df.reindex(new_index)
    df_filled['HR'] = df_filled['HR'].interpolate(method='time').fillna(0).astype(int)
    df_filled['RR'] = df_filled['RR'].interpolate(method='time').fillna(0).astype(int)
    

    df_filled['Enrollment'] = df_filled['Enrollment'].ffill()
    
    # 3. 다시 'date'와 'time' 열로 분리하기
    # 인덱스(일시)에서 날짜와 시간을 각각 추출합니다.
    df_filled['VS date'] = df_filled.index.strftime('%Y-%m-%d')
    df_filled['VS time'] = df_filled.index.strftime('%H:%M')
    
    # 4. 인덱스 초기화 및 컬럼 정리
    df_final = df_filled.reset_index(drop=True)
    df_final = df_final[['Enrollment', 'VS date', 'VS time', 'HR', 'RR', 'Event']]
    
    # 결과 출력
    print(df_final)
    
    user_text = "C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭/interpoled_case_10%/interpoled_"
    output_file = f"{user_text}{patient_number}.xlsx"
    
    df_final.to_excel(output_file, index=False)
    