# -*- coding: utf-8 -*-
"""
Created on Thu Jan 29 13:06:06 2026

@author: 1
"""

import pandas as pd
import os
import re
import matplotlib.pyplot as plt
from lifelines import KaplanMeierFitter
from concurrent.futures import ProcessPoolExecutor, as_completed
from tqdm import tqdm  # 진행바 라이브러리 추가

# --- 설정값 ---
KEYWORDS = ["사망", "asystol", "expire"]
SET1_EXCEL = r'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/2023-2024 ICU 명단(필터링).xlsx'
SET1_FOLDER = r'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/23_24년병합'
SET2_EXCEL = r'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/ICU명단(2025.05까지)필터링.xls'
SET2_FOLDER = r'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년병합2'

# [핵심] 병렬로 처리할 함수 (독립적으로 실행 가능해야 함)
def process_single_patient(args):
    file_path, gender, keywords = args
    try:
        # 엔진 고정 및 로드
        pdf = pd.read_excel(file_path, header=None, engine='openpyxl')
        
        row_4_str = " ".join(pdf.iloc[3, :].fillna('').astype(str)).lower()
        event = 1 if any(kw.lower() in row_4_str for kw in keywords) else 0
        
        last_col = pdf.shape[1] - 1
        start_dt = pd.to_datetime(f"{pdf.iloc[0, 3]} {pdf.iloc[2, 3]}")
        end_dt = pd.to_datetime(f"{pdf.iloc[0, last_col]} {pdf.iloc[2, last_col]}")
        
        duration_hours = (end_dt - start_dt).total_seconds() / 3600
        
        if duration_hours >= 0:
            return {'Gender': gender, 'Duration_Hours': duration_hours, 'Event': event}
    except:
        pass
    return None

def get_data_with_progress():
    configs = [(SET1_EXCEL, SET1_FOLDER), (SET2_EXCEL, SET2_FOLDER)]
    tasks = []
    
    # 1. 작업 리스트 구성
    for excel_path, folder_path in configs:
        if not os.path.exists(excel_path) or not os.path.exists(folder_path): continue
        
        master = pd.read_excel(excel_path)
        id_col, gender_col = master.columns[0], master.columns[4]
        file_map = {re.sub(r'[^0-9]', '', f): f for f in os.listdir(folder_path) if f.endswith(('.xlsx', '.xls'))}
        
        for _, row in master.iterrows():
            p_id = re.sub(r'[^0-9]', '', str(row[id_col]))
            if p_id in file_map:
                f_path = os.path.join(folder_path, file_map[p_id])
                tasks.append((f_path, row[gender_col], KEYWORDS))

    # 2. 멀티프로세싱 + tqdm 진행바 실행
    results = []
    print(f"🚀 분석 시작 (총 {len(tasks)}개 파일)")
    
    with ProcessPoolExecutor() as executor:
        # 작업을 제출하고 future 객체들을 리스트로 보관
        futures = [executor.submit(process_single_patient, task) for task in tasks]
        
        # as_completed를 사용하여 완료되는 순서대로 진행바 업데이트
        # total은 전체 작업 개수, desc는 표시될 문구
        for future in tqdm(as_completed(futures), total=len(futures), desc="Processing Patients"):
            res = future.result()
            if res:
                results.append(res)
            
    return pd.DataFrame(results)

# --- 메인 실행부 ---
if __name__ == '__main__':
    df_final = get_data_with_progress()

    if not df_final.empty:
        # 생존곡선 시각화 로직 동일...
        plt.figure(figsize=(10, 6))
        kmf = KaplanMeierFitter()
        for name, group in df_final.groupby('Gender'):
            kmf.fit(group['Duration_Hours'], event_observed=group['Event'], label=name)
            kmf.plot_survival_function(ci_show=False)
        
        plt.title('Survival Analysis with Progress Tracking')
        plt.xlabel('Hours')
        plt.ylabel('Survival Probability')
        plt.show()
        print(f"\n✅ 최종 {len(df_final)}명 분석 완료.")