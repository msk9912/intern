# -*- coding: utf-8 -*-
"""
Created on Mon Jan 26 15:25:34 2026

@author: 1
"""


import pandas as pd
import numpy as np
import os
import re
from multiprocessing import Pool, cpu_count

# -----------------------------
# 1. 기존 핵심 로직 함수
# -----------------------------

def merge_columns_if_not_identical(list1, list2):
    """두 리스트를 순서를 유지하며 중복 없이 병합"""
    if list1 == list2:
        return list1.copy()

    result = []
    set1 = set(list1)
    pending = []
    i2 = 0

    for item1 in list1:
        while i2 < len(list2) and list2[i2] != item1:
            if list2[i2] not in set1 and list2[i2] not in pending:
                pending.append(list2[i2])
            i2 += 1

        result.extend(pending)
        pending.clear()
        result.append(item1)

        if i2 < len(list2) and list2[i2] == item1:
            i2 += 1

    while i2 < len(list2):
        if list2[i2] not in set1 and list2[i2] not in result:
            result.append(list2[i2])
        i2 += 1

    return result

# -----------------------------
# 2. 멀티 프로세싱용 워커 함수
# -----------------------------

def get_third_column_worker(args):
    """
    각 프로세스가 실행할 함수.
    특정 파일에서 3번째 열(index 2)만 읽어 리스트로 반환.
    """
    input_dir, file_name = args
    file_path = os.path.join(input_dir, file_name)
    try:
        # 성능 최적화: 3열(index 2)만 읽고, 문자열로 처리
        df = pd.read_excel(file_path, usecols=[2], header=None, dtype=str)
        # 3열 추출 후 결측치 제거 및 리스트 변환
        return df.iloc[:, 0].dropna().tolist()
    except Exception as e:
        print(f"파일 읽기 오류 ({file_name}): {e}")
        return []

# -----------------------------
# 3. 메인 프로세스 제어 함수
# -----------------------------

def run_parallel_merging(input_dir):
    # (1) 파일 리스트 준비 및 정렬
    all_files = [f for f in os.listdir(input_dir) if f.endswith(('.xlsx', '.xls'))]
    
    def extract_number(s):
        nums = re.findall(r'\d+', s)
        return int(nums[0]) if nums else s
    
    all_files.sort(key=extract_number)
    
    if not all_files:
        print("처리할 엑셀 파일이 없습니다.")
        return []

    print(f"총 {len(all_files)}개 파일 처리 시작...")

    # (2) 멀티 프로세싱으로 데이터 추출 (I/O 병렬화)
    # CPU 코어 개수에 맞춰 프로세스 풀 생성
    task_args = [(input_dir, f) for f in all_files]
    
    with Pool(processes=cpu_count()) as pool:
        # 모든 파일의 3열 리스트를 담은 리스트의 리스트 반환
        all_col_lists = pool.map(get_third_column_worker, task_args)

    # (3) 리스트 병합 (CPU 연산)
    # 병합은 순서가 중요하므로 추출된 결과들을 순차적으로 merge_columns_if_not_identical 적용
    print("데이터 병합 중...")
    if not all_col_lists:
        return []

    merged_result = all_col_lists[0]
    for i in range(1, len(all_col_lists)):
        merged_result = merge_columns_if_not_identical(merged_result, all_col_lists[i])
        if i % 10 == 0:  # 진행 상황 표시
            print(f"진행도: {i}/{len(all_col_lists)} 파일 병합 완료")

    return merged_result

# -----------------------------
# 4. 실행부
# -----------------------------
if __name__ == "__main__":
    # 실제 파일이 있는 폴더 경로를 입력하세요.
    target_folder = "C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년병합" 
    
    if os.path.exists(target_folder):
        import time
        start = time.time()
        
        final_list = run_parallel_merging(target_folder)
        pd.Series(final_list).to_excel("C:/Users/1/Desktop/2025 심정지 예측 모델/test2.xlsx", index=False, header=False)

        print("엑셀 저장 완료!")     
        print("\n" + "="*30)
        print(f"최종 병합 결과 요약")
        print(f"총 항목 수: {len(final_list)}개")
        print(f"소요 시간: {time.time() - start:.2f}초")
        print("="*30)
        
        # 결과 확인 (상위 20개)
        print("결과 샘플:", final_list[:20])
    else:
        print(f"경로를 찾을 수 없습니다: {target_folder}")