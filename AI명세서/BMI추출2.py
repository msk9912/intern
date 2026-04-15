# -*- coding: utf-8 -*-
"""
Created on Tue Jan 27 16:37:28 2026

@author: 1
"""

import pandas as pd
import os
import re
import glob
import numpy as np
from scipy import stats
from multiprocessing import Pool, cpu_count
from tqdm import tqdm

# --- 1. 설정 영역 ---
search_word1 = '신장(㎝)'
search_word2 = '체중(㎏)'
target_col_idx = 2
data_start_idx = 2
folders = ['C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/23_24년병합',
           'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년병합']

def process_single_file(args):
    """멀티프로세싱을 위해 파일 하나를 처리하는 로직을 분리"""
    file_path, set_number = args
    try:
        file_name_raw = os.path.basename(file_path)
        file_id = re.sub(r'[^0-9]', '', file_name_raw)
        
        # 엑셀 읽기 (가장 오래 걸리는 구간)
        df = pd.read_excel(file_path)
        val1, val2 = None, None

        # 신장 찾기
        rows1 = df[df.iloc[:, target_col_idx].astype(str).str.strip() == search_word1]
        for _, row in rows1.iterrows():
            nums = pd.to_numeric(row.iloc[data_start_idx:], errors='coerce').dropna()
            if not nums.empty:
                val1 = nums.iloc[0]
                break

        # 체중 찾기
        rows2 = df[df.iloc[:, target_col_idx].astype(str).str.strip() == search_word2]
        for _, row in rows2.iterrows():
            nums = pd.to_numeric(row.iloc[data_start_idx:], errors='coerce').dropna()
            if not nums.empty:
                val2 = nums.iloc[0]
                break

        if val1 is not None and val2 is not None and val1 > 0:
            bmi = round(val2 / ((val1 / 100) ** 2), 1)
            return [set_number, file_id, val1, val2, bmi]
    except:
        return None
    return None

if __name__ == '__main__':
    all_tasks = []
    
    # 1. 처리할 모든 파일 목록 만들기
    for idx, folder in enumerate(folders):
        set_num = idx + 1
        files = glob.glob(os.path.join(folder, '*.xlsx'))
        for f in files:
            all_tasks.append((f, set_num))

    print(f"총 {len(all_tasks)}개의 파일을 처리합니다. (CPU 코어 {cpu_count()}개 사용)")

    # 2. 멀티프로세싱 실행
    # Pool()은 내 컴퓨터의 CPU 코어를 모두 동원합니다.
    with Pool(processes=cpu_count()) as pool:
        # tqdm을 사용하여 실시간 진행률 표시
        results = list(tqdm(pool.imap(process_single_file, all_tasks), 
                            total=len(all_tasks), 
                            desc="전체 파일 분석 중"))

    # 3. 결과 정리 및 저장
    final_results = [r for r in results if r is not None]
    final_df = pd.DataFrame(final_results, columns=['Set', 'ID', 'Height', 'Weight', 'BMI'])
    
    final_df.to_excel('C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/BMI추출.xlsx', index=False)
    
    print(f"\n✅ 완료! 유효 데이터 {len(final_df)}건 저장됨.")