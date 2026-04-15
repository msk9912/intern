# -*- coding: utf-8 -*-
"""
Created on Fri Jan 23 15:39:48 2026

@author: 1
"""

import os
import pandas as pd
import re
from multiprocessing import Pool, cpu_count



# 숫자 기준 정렬 함수
def numeric_sort(value):
    # 파일 이름에서 숫자만 추출
    num = re.findall(r'\d+', value)
    return int(num[0]) if num else float('inf')  # 숫자가 없으면 마지막으로


# 2. 파일 하나를 처리할 핵심 함수 (프로세스별로 실행됨)
def process_single_file(file_info):
    file_path, file_name, number = file_info
    
    try:
        # 엑셀 파일 읽기
        df = pd.read_excel(file_path, header=None)
        
        # 1행(index 0)과 4행(index 3), C열(index 2)부터 끝까지 추출
        # iloc[row_index, col_index:]
        first_row = df.iloc[0, 3:].values
        third_row = df.iloc[3, 3:].values
        # dates = df.columns[2:] # VS date가 컬럼명일 경우 대비
        
        # 각 파일별 결과를 임시 DataFrame으로 생성
        temp_df = pd.DataFrame({
            "Enrollment": number,
            "VS date": first_row,
            "Event": third_row
        })
        return temp_df
    except Exception as e:
        print(f"Error processing {file_name}: {e}")
        return None

if __name__ == "__main__":
    input_dir = "C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년병합2"           # 원본 엑셀 파일이 있는 폴더

    
    # 파일 목록 정렬 및 정보 구성
    all_files = [f for f in os.listdir(input_dir) if f.endswith(".xlsx")]
    all_files.sort(key=numeric_sort)
    
    print(f"🚀 총 {len(all_files)}개 파일 병렬 분석 시작... (코어 {cpu_count()}개 사용)")
    
    # 함수에 전달할 인자 리스트 만들기 (파일패스, 파일명, 환자번호)
    tasks = [
        (os.path.join(input_dir, f), f, numeric_sort(f)) 
        for f in all_files
    ]

    # 3. 멀티 프로세싱 실행
    # cpu_count()를 쓰거나 프로세스 개수를 지정 (예: processes=4)
    with Pool(processes=os.cpu_count()) as pool:
        result_dfs = pool.map(process_single_file, tasks)

    # 4. 결과 합치기
    # None 값을 제외하고 모두 합침
    final_df = pd.concat([res for res in result_dfs if res is not None], ignore_index=True)
    
    print(final_df.head())
    final_df.to_excel("C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/event25년.xlsx", index=False)