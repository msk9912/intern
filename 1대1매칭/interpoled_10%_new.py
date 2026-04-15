# -*- coding: utf-8 -*-
"""
Created on Wed Jan  7 16:58:42 2026

@author: 1
"""

import pandas as pd
import os
import re


# 숫자 기준 정렬 함수
def numeric_sort(value):
    # 파일 이름에서 숫자만 추출
    num = re.findall(r'\d+', value)
    return int(num[0]) if num else float('inf')  # 숫자가 없으면 마지막으로

# 4️⃣ 그룹별 1분 단위 보간 함수
def resample_1min(x):
    x_copy = x.copy()
    # 1분 단위 전체 index 생성 (00:00 ~ 23:59)
    start_time = x_copy.index.min().normalize()
    end_time = start_time + pd.Timedelta(hours=23, minutes=59)
    full_index = pd.date_range(start=start_time, end=end_time, freq='1min')
    
    # reindex → interpolate(method='time')
    x_copy = x_copy.reindex(full_index)
    numeric_cols = x_copy.select_dtypes(include='number').columns
    x_copy[numeric_cols] = x_copy[numeric_cols].interpolate(method='time')
    x_copy = x_copy.ffill().bfill()
    
    return x_copy



input_dir = "C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭/Matched_control_10%"

# 파일 목록 가져와서 숫자 기준 정렬
files = sorted(os.listdir(input_dir), key=numeric_sort)





 # 5. 폴더 내 파일 탐색
for file in files:
    
    file_path = os.path.join(input_dir, file)
    
    # 파일 번호 추출 (파일 이름 숫자->환자번호)
    patient_number = numeric_sort(file)
    df = pd.read_excel(file_path, header=0)
    # 그룹별 1분 단위 보간

    
    # 2️⃣ VS time datetime 변환
    df["VS time"] = pd.to_datetime(df["VS time"], format="%H:%M")
    df = df.dropna(subset=["VS time"])
    df = df.sort_values(["VS date", "VS time"])
    
    # 3️⃣ _datetime 생성 (계산용)
    df['_datetime'] = pd.to_datetime(df['VS date'].astype(str) + ' ' + df['VS time'].dt.strftime('%H:%M'))
    df = df.set_index('_datetime')
    print(df)
    first_row_dt = df.index[0]  
    print(first_row_dt)
   
    # 5️⃣ groupby + apply
    df_1min = df.groupby('VS date', group_keys=False).apply(resample_1min).reset_index()
    
    # 6️⃣ 계산용 _datetime을 date / time으로 분리
    df_1min['VS date'] = df_1min['index'].dt.strftime('%Y-%m-%d')
    df_1min['VS time'] = df_1min['index'].dt.strftime('%H:%M')
    
    
    # 7️⃣ HR / RR 정수화
    for col in ['HR', 'RR']:
        df_1min[col] = pd.to_numeric(df_1min[col], errors='coerce').fillna(0).astype(int)
    
    print(df.index)
    df = df.loc[df.index >= first_row_dt]
    
    # 8️⃣ 필요 없는 컬럼 제거
    df_1min = df_1min[['Enrollment', 'VS date', 'VS time', 'HR', 'RR', 'Event']]
    


  
    
    user_text = "C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭/interpoled_control_10%/interpoled_"
    output_file = f"{user_text}{patient_number}.xlsx"
    
    df_1min.to_excel(output_file, index=False)