# -*- coding: utf-8 -*-
"""
Created on Tue Jan  6 17:04:18 2026

@author: 1
"""

import pandas as pd
import os
import re

# -----------------------------
# 숫자 추출용 함수 (하나만 사용)
# -----------------------------
def extract_number(filename):
    """
    파일 이름 끝에서 숫자 추출
    예: "Report_1.xlsx" → 1
    """
    basename = os.path.basename(filename)
    match = re.search(r'(\d+)(?=\.xlsx$)', basename)
    if match:
        return int(match.group(1))
    else:
        return float('inf')
    

INPUT_FILE_PATINFO = "C:/Users/1/Desktop/Intern_7th/patient_info_2025.xlsx"


# 파일 경로 변경 필요
input_folder = "C:/Users/1/Desktop/2025 심정지 예측 모델/데이터병합/output_rear_final_2025_병합본_종합"

files_sorted = sorted(input_folder, key=extract_number)
    
for file in files_sorted:


    # 2️⃣ 사용자가 지정한 문자
    # 파일 경로 변경 필요
    user_text = "C:/Users/1/Desktop/엑셀파일정리본/데이터추출/데이터추출"

    # 3️⃣ 최종 출력 파일명 생성
    OUTPUT_FILE = f"{user_text}{num}.xlsx"

    print(OUTPUT_FILE)  # 홍길동_data.xlsx


    # 3열 기준 키워드와 출력 컬럼명 매핑
    KEYWORDS_MAP = {

         "맥박(회/분)": "HR", "호흡(회/분)": "RR", "Event": "Event"
    }

    # ======================
    # 엑셀 읽기 (헤더 없이)
    # ======================
    df = pd.read_excel(INPUT_FILE, header=None)

    # 1행 병합 셀 처리
    df.iloc[0] = df.iloc[0].ffill()

    results = []

    # 1행과 3행(D열부터)
    first_row = df.iloc[0, 2:].to_frame(name="VS date")   # 0행, 4열부터
    third_row = df.iloc[2, 2:].to_frame(name="VS time")   # 2행, 4열부터
    results.extend([first_row, third_row])

    # ======================
    # 키워드 행 처리 (4열부터)
    # ======================
    for keyword, col_name in KEYWORDS_MAP.items():
        matched = df.loc[df.iloc[:, 2] == keyword]  # 3열 기준
        if matched.empty:
            print(f"⚠️ '{keyword}' : 데이터 없음")
            continue
        row = matched.iloc[0, 2:].to_frame(name=col_name)  # 4열부터 변환
        results.append(row)

    # ======================
    # 최종 합치기
    # ======================
    final = pd.concat(results, axis=1)

    # ======================
    # 1열(A열) 제거
    # ======================
    final = final.iloc[1:]  # 0번째 행 제거 → 1열(A열 제거)
    # 또는 필요 시 final.drop(final.columns[0], axis=1, inplace=True)


    # ======================
    # 맨 왼쪽 열 추가
    # ======================
    final.insert(0, "Enrollment", num)

    # ======================
    # 저장
    # ======================
    final.to_excel(OUTPUT_FILE, index=False)
