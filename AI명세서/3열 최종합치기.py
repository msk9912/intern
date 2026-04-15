# -*- coding: utf-8 -*-
"""
Created on Mon Jan 26 16:47:22 2026

@author: 1
"""

import pandas as pd
import re
import os

def merge_columns_if_not_identical(list1, list2):
    # (원문 로직 유지)
    if list1 == list2: return list1.copy()
    result, set1, pending, i2 = [], set(list1), [], 0
    for item1 in list1:
        while i2 < len(list2) and list2[i2] != item1:
            if list2[i2] not in set1 and list2[i2] not in pending:
                pending.append(list2[i2])
            i2 += 1
        result.extend(pending)
        pending.clear()
        result.append(item1)
        if i2 < len(list2) and list2[i2] == item1: i2 += 1
    while i2 < len(list2):
        if list2[i2] not in set1 and list2[i2] not in result:
            result.append(list2[i2])
        i2 += 1
    return result

# 1. 파일 경로 설정
path1 = "C:/Users/1/Desktop/2025 심정지 예측 모델/test1.xlsx"
path2 = "C:/Users/1/Desktop/2025 심정지 예측 모델/test2.xlsx"

# 2. 데이터 읽기 (dtype=str로 고정하여 숫자/문자 섞임 방지)
# 1열 데이터이므로 index 0 사용
s1 = pd.read_excel(path1, header=None, dtype=str).iloc[:, 0].dropna().tolist()
s2 = pd.read_excel(path2, header=None, dtype=str).iloc[:, 0].dropna().tolist()

# 💡 여기서 체크! 만약 s1과 s2의 순서 자체가 이미 원본과 다르다면 
# 엑셀을 저장할 때 정렬 옵션이 들어갔는지 확인해야 합니다.
\
# 3. 병합 (s1의 순서를 기준으로 s2의 새로운 값을 병합)
final_list = merge_columns_if_not_identical(s1, s2)

# 4. 저장
save_path = "C:/Users/1/Desktop/2025 심정지 예측 모델/final_fixed.xlsx"
pd.Series(final_list).to_excel(save_path, index=False, header=False)

print("순서 교정 및 병합 완료!")