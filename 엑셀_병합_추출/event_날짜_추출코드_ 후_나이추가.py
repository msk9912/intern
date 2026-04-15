# -*- coding: utf-8 -*-
"""
Created on Tue Dec 30 13:23:05 2025

@author: 1
"""

import pandas as pd
# import os

# ======================
# 설정값
# ======================

INPUT_FILE_PATINFO = "C:/Users/1/Desktop/Intern_7th/patient_info_2025.xlsx"

for i in range(300, 301):
    num = f"{i}"
    
    # 2️⃣ 사용자가 지정한 문자
    user_text1 = "C:/Users/1/Desktop/엑셀파일정리본/데이터추출/데이터추출"
    
    # 3️⃣ 최종 출력 파일명 생성
    INPUT_FILE = f"{user_text1}{num}.xlsx"
    
    # ======================
    # 엑셀 읽기 (헤더 없이)
    # ======================
    
    df_pat = pd.read_excel(INPUT_FILE_PATINFO, header=None)
    df = pd.read_excel(INPUT_FILE)
    



    results = []
    
    # results.append(df)
    
    age = df_pat.iloc[i, 2]
    age = int(age)
    
    # ======================
    # 맨 왼쪽 열 추가
    # ======================
    df.insert(1, "Age", age)
    
    # ======================
    # 최종 합치기
    # ======================
    # final = pd.concat([results, df], axis=1)
    
    
    # 2️⃣ 사용자가 지정한 문자
    user_text = "C:/Users/1/Desktop/엑셀파일정리본/데이터추출나이포함/데이터추출나이포함"

    # 3️⃣ 최종 출력 파일명 생성
    OUTPUT_FILE = f"{user_text}{num}.xlsx"
    
    # ======================
    # 저장
    # ======================
    df.to_excel(OUTPUT_FILE, index=False)