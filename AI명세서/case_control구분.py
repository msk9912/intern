# -*- coding: utf-8 -*-
"""
Created on Tue Jan 27 14:03:06 2026

@author: 1
"""

import pandas as pd
import os
import shutil
import re

# -----------------------------
# 설정
# -----------------------------
input_dir = "C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년병합2"
match_folder = "C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년case"
no_match_folder = "C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년control"

# 단어 목록 (단독 단어만 매칭)
cpr_keys = [
    'compression', 'cpr', 'arrest', 'v-fib', 'vfib', 'v-tach', 'vtach', 'v.tach', 'v tach',
    'pea', 'pulseless', 'torsa', 'torse', 'defib', 'epi 1@', 'epi1@', 'epinephrine1@', 
    'epinephrine 1@', 'epi', 'epi1A', 'epi 1A', 'epi1amp', 'asyst', 'stol', 'a-sys', 
    'asys', 'epi 1amp', 'a-fib', 'afib', 'a fib', 'a.fib', '150J', '200J'
]  # 필요하면 추가 가능

# -----------------------------
# 폴더 생성
# -----------------------------
os.makedirs(match_folder, exist_ok=True)
os.makedirs(no_match_folder, exist_ok=True)

# -----------------------------
# 단어별 정규식 패턴 미리 생성
# -----------------------------
pattern = re.compile(r"\b(" + "|".join(cpr_keys) + r")\b", re.IGNORECASE)

# -----------------------------
# 엑셀 파일 반복
# -----------------------------
for file in os.listdir(input_dir):
    if not file.endswith(".xlsx"):
        continue

    file_path = os.path.join(input_dir, file)
    
    # 엑셀 전체를 문자열로 합치기
    df = pd.read_excel(file_path, header=None, dtype=str)
    text = " ".join(df.fillna("").values.flatten())

    # 단어 매칭 여부 확인
    if pattern.search(text):
        # 매칭된 경우 match_folder에 복사
        save_path = os.path.join(match_folder, file)
    else:
        # 매칭 안된 경우 no_match_folder에 복사
        save_path = os.path.join(no_match_folder, file)

    # 파일 복사
    shutil.copy(file_path, save_path)

print("작업 완료!")
