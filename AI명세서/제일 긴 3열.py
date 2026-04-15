# -*- coding: utf-8 -*-
"""
Created on Mon Jan 26 16:58:53 2026

@author: 1
"""

import pandas as pd
import os
import re
from multiprocessing import Pool, cpu_count

# 1. 파일별로 행(row) 개수를 확인하는 워커 함수
def get_row_count(args):
    input_dir, file_name = args
    file_path = os.path.join(input_dir, file_name)
    try:
        # 3열(index 2)만 읽어서 실제 데이터가 있는 행의 개수를 반환
        df = pd.read_excel(file_path, usecols=[2], header=None)
        count = len(df.iloc[:, 0].dropna())
        return (file_name, count)
    except Exception as e:
        print(f"파일 읽기 오류 ({file_name}): {e}")
        return (file_name, 0)

if __name__ == "__main__":
    # --- 설정 영역 ---
    input_folder = "C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/23_24년병합" # 엑셀 파일들이 있는 폴더
    save_path = "C:/Users/1/Desktop/2025 심정지 예측 모델/longest_column.xlsx"
    
    # (1) 파일 리스트 가져오기
    files = [f for f in os.listdir(input_folder) if f.endswith(('.xlsx', '.xls'))]
    
    if not files:
        print("폴더에 엑셀 파일이 없습니다.")
    else:
        # (2) 멀티 프로세싱으로 각 파일의 3열 길이 확인
        print(f"총 {len(files)}개 파일의 길이를 측정 중...")
        task_args = [(input_folder, f) for f in files]
        
        with Pool(processes=cpu_count()) as pool:
            counts = pool.map(get_row_count, task_args)
        
        # (3) 가장 길이가 긴 파일 찾기
        # counts는 [('file1.xlsx', 100), ('file2.xlsx', 150), ...] 형태
        longest_file_info = max(counts, key=lambda x: x[1])
        target_file = longest_file_info[0]
        max_length = longest_file_info[1]
        
        print(f"\n가장 긴 파일: {target_file}")
        print(f"데이터 개수: {max_length}개")

        # (4) 해당 파일의 3열만 뽑아서 저장
        print(f"추출 및 저장 중...")
        final_df = pd.read_excel(os.path.join(input_folder, target_file), usecols=[2], header=None)
        
        # 결측치 제거 후 저장 (한 줄 처리)
        pd.Series(final_df.iloc[:, 0].dropna().tolist()).to_excel(save_path, index=False, header=False)
        
        print(f"완료! 저장 위치: {save_path}")