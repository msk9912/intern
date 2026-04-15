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


input_dir = "C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭/Matched_control_10%"

# 파일 목록 가져와서 숫자 기준 정렬
files = sorted(os.listdir(input_dir), key=numeric_sort)





 # 5. 폴더 내 파일 탐색
for file in files:
    
    file_path = os.path.join(input_dir, file)
    
    # 파일 번호 추출 (파일 이름 숫자->환자번호)
    patient_number = numeric_sort(file)
    df = pd.read_excel(file_path, header=0)
    df["VS time"] = pd.to_datetime(df["VS time"], format="%H:%M")
    df = df.dropna(subset=["VS time"])
    df = df.sort_values(["VS date", "VS time"])
    
    df_1min = (
        df
        .groupby("VS date", group_keys=False)
        .apply(lambda x: (
            x.set_index("VS time")
             .resample("1min", origin="start")
             .asfreq()
             .interpolate(method="time")
        ))
        .reset_index()
        )
    df_1min["VS date"] = df_1min["VS date"].ffill()

    df_1min["HR"] = df_1min["HR"].fillna(0).astype(int)
    df_1min["RR"] = df_1min["RR"].fillna(0).astype(int)


    
    df_1min = df_1min[["Enrollment", "Age", "VS date", "VS time", "HR",	"RR", "Event"]]
    
    df_1min["VS time"] = df_1min["VS time"].dt.strftime("%H:%M")



  
    
    user_text = "C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭/interpoled_control_10%/interpoled_"
    output_file = f"{user_text}{patient_number}.xlsx"
    
    df_1min.to_excel(output_file, index=False)
    







