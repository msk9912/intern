# -*- coding: utf-8 -*-
"""
Created on Wed Jan 21 17:11:10 2026

@author: 1
"""

import os
import pandas as pd
from datetime import datetime
from natsort import natsorted
from openpyxl import load_workbook
from multiprocessing import Pool, cpu_count

# 1. 한 개의 파일을 처리하는 단독 함수 (CPU 코어 하나당 이 함수 하나가 실행됨)
def process_file(args):
    folder_path, file = args
    full_path = os.path.join(folder_path, file)
    try:
        # openpyxl 최적화 모드
        wb = load_workbook(full_path, read_only=True, data_only=True)
        ws = wb.active

        # 파일명 숫자 추출
        file_name_only = os.path.splitext(file)[0]
        try:
            file_num = int(file_name_only)
        except:
            file_num = file_name_only

        # 셀 데이터 추출
        s_val = ws.cell(row=1, column=4).value
        e_val = ws.cell(row=1, column=ws.max_column).value
        wb.close()

        # 날짜 파싱 함수
        def parse_date(val):
            if isinstance(val, datetime): return val
            str_val = str(val).strip().split(' ')[0]
            return datetime.strptime(str_val, "%Y-%m-%d")

        start_dt = parse_date(s_val)
        end_dt = parse_date(e_val)
        elapsed_days = (end_dt - start_dt).days + 1

        return {'파일번호': file_num, '경과일수': elapsed_days}
    except Exception as e:
        return None # 에러 발생 시 무시

# 2. 메인 실행 함수
def get_patient_times_parallel(folder_path, extension):
    files = [f for f in os.listdir(folder_path) if f.lower().endswith(extension)]
    files = natsorted(files)
    
    # 전달할 인자 리스트 생성
    args_list = [(folder_path, f) for f in files]
    
    print(f"\n[병렬 모드] {len(files)}개 파일 처리를 시작합니다. (코어 {cpu_count()}개 사용)")

    # 멀티프로세싱 Pool 생성
    with Pool(processes=cpu_count()) as pool:
        # 파일을 병렬로 처리
        results = pool.map(process_file, args_list)
    
    # None(에러 데이터) 제거 후 데이터프레임 변환
    final_results = [r for r in results if r is not None]
    return pd.DataFrame(final_results)

if __name__ == '__main__':
    # ※ 중요: 멀티프로세싱은 반드시 if __name__ == '__main__': 아래에서 실행해야 합니다.
    folder1 = "C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년병합2"
    folder2 = "C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/23_24년병합"
    
    # 폴더 처리 (동시에 여러 파일 처리)
    df1 = get_patient_times_parallel(folder1, '.xlsx')
    df2 = get_patient_times_parallel(folder2, '.xlsx')

    # 합치기 및 저장
    all_patient_times = pd.concat([df1, df2], axis=0, ignore_index=True)
    all_patient_times.to_excel("C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/ICU재원일수.xlsx", index=False)
    print(f"작성 완료! 총 {len(all_patient_times)}개 데이터 저장됨.")
    
    