# -*- coding: utf-8 -*-
"""
Created on Tue Jan 20 12:44:56 2026

@author: 1
"""

import os
import re

folder_path = r'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년병합'
all_numbers = set(range(1, 839))
existing_numbers = set()

# 파일 목록 읽기
for filename in os.listdir(folder_path):
    # 파일명에서 숫자만 찾아내기
    match = re.search(r'\d+', filename)
    if match:
        existing_numbers.add(int(match.group()))

# 빠진 번호 계산
missing_numbers = sorted(list(all_numbers - existing_numbers))

print(f"빠진 번호 개수: {len(missing_numbers)}개")
print(f"빠진 번호 목록: {missing_numbers}")