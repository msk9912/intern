# -*- coding: utf-8 -*-
"""
Created on Wed Jan  7 15:33:25 2026

@author: 1
"""

import pandas as pd
import os
import shutil


df = pd.read_excel("C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭/matched_result_10%_LOSFiltered.xlsx")
folder_path = r"C:/Users/1/Desktop/2025 심정지 예측 모델/데이터병합/데이터추출나이포함"
# 4. 새로 생성할 폴더
new_folder = "C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭/Matched_case_10%"
os.makedirs(new_folder, exist_ok=True)

# 0번째 열만 추출 (Series)
target_nums = df.iloc[:, 0]

for num in target_nums:
    # # NaN 방지
    # if pd.isna(num):
    #     continue
    num = int(num)   # 혹시 float로 읽혔을 경우 대비

    for f in os.listdir(folder_path):
        if f.endswith("데이터추출나이포함"+str(num) + ".xlsx"):
            print(f)
            shutil.copy2(os.path.join(folder_path, f), new_folder)
            print(f"{f} → {new_folder}")

    
