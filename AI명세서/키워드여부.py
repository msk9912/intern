# -*- coding: utf-8 -*-
"""
Created on Tue Jan 20 15:13:31 2026

@author: 1
"""

import pandas as pd
import os
import re

folder_path = r'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/23_24년병합'
target_row = 0 
keywords = ["EICU", "MICU", "NSICU", "SICU"] # 찾고 싶은 키워드들

pattern = re.compile(r"\b(" + "|".join(keywords) + r")\b", re.IGNORECASE)

missing_files = [] # 키워드가 발견되지 않은 파일명을 담을 리스트
total_files = 0

for filename in os.listdir(folder_path):
    if filename.endswith(('.xlsx', '.xls')):
        total_files += 1
        file_path = os.path.join(folder_path, filename)
        
        # 엑셀 전체를 문자열로 합치기
        df = pd.read_excel(file_path, header=None, dtype=str)
        text = " ".join(df.fillna("").values.flatten())
        
        if pattern.search(text):
            continue
        else:
            missing_files.append(filename)
            print(filename)


# 결과 출력
print(f"--- 분석 결과 ---")
print(f"전체 파일 개수: {total_files}개")
print(f"키워드가 없는 파일 개수: {len(missing_files)}개")
print(f"키워드가 있는 파일 개수: {total_files - len(missing_files)}개")

# 없는 파일 목록 확인 (상위 30개)
if missing_files:
    print("\n[키워드 미포함 파일 목록 (상위 30개)]")
    for f in missing_files[:30]:
        print(f)