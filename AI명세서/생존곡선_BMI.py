# -*- coding: utf-8 -*-
"""
Created on Thu Jan 29 16:19:27 2026

@author: 1
"""

import pandas as pd
import os
import re
import matplotlib.pyplot as plt
import platform
from lifelines import KaplanMeierFitter
from lifelines.statistics import multivariate_logrank_test
from concurrent.futures import ProcessPoolExecutor, as_completed
from tqdm import tqdm

# --- 1. 한글 폰트 설정 ---
if platform.system() == 'Windows':
    plt.rc('font', family='Malgun Gothic')
elif platform.system() == 'Darwin':
    plt.rc('font', family='AppleGothic')
plt.rcParams['axes.unicode_minus'] = False

# --- 2. 설정값 ---
KEYWORDS = ["사망", "asystol", "expire"]
MASTER_EXCEL = r'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/BMI추출.xlsx'  # 기준 엑셀 파일 (1개)
FOLDER1 = r'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/23_24년병합'
FOLDER2 = r'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년병합2'

def process_single_patient(args):
    file_path, bmi, keywords = args
    try:
        # 엔진을 openpyxl로 고정하여 안정적으로 로드
        pdf = pd.read_excel(file_path, header=None, engine='openpyxl')
        row_4_str = " ".join(pdf.iloc[3, :].fillna('').astype(str)).lower()
        event = 1 if any(kw.lower() in row_4_str for kw in keywords) else 0
        
        last_col = pdf.shape[1] - 1
        start_dt = pd.to_datetime(f"{pdf.iloc[0, 3]} {pdf.iloc[2, 3]}")
        end_dt = pd.to_datetime(f"{pdf.iloc[0, last_col]} {pdf.iloc[2, last_col]}")
        duration_hours = (end_dt - start_dt).total_seconds() / 3600
        
        if duration_hours >= 0:
            return {'BMI': bmi, 'Duration_Hours': duration_hours, 'Event': event}
    except:
        return None

def get_bmi_data():
    # [중요] 모든 데이터를 문자열(str)로 읽어 1.0이나 0 누락 현상 방지
    master = pd.read_excel(MASTER_EXCEL, dtype=str)
    
    tasks = []
    # 파일 목록 확보 시 숫자만 추출하여 매칭 준비
    files1 = {re.sub(r'[^0-9]', '', f): f for f in os.listdir(FOLDER1) if f.lower().endswith(('.xlsx', '.xls'))}
    files2 = {re.sub(r'[^0-9]', '', f): f for f in os.listdir(FOLDER2) if f.lower().endswith(('.xlsx', '.xls'))}

    print(f"📂 폴더 1 파일 수: {len(files1)} | 폴더 2 파일 수: {len(files2)}")

    matched_count = 0
    for i, row in master.iterrows():
        # 1열(폴더구분), 2열(환자번호), 5열(BMI)
        # 소수점(.0)이 붙어있다면 제거하고 순수 숫자 문자열만 추출
        folder_raw = str(row.iloc[0]).split('.')[0].strip() 
        p_id_raw = re.sub(r'[^0-9]', '', str(row.iloc[1]))
        bmi_val = row.iloc[4]

        # 매칭 로직
        target_path = None
        if folder_raw == '1' and p_id_raw in files1:
            target_path = os.path.join(FOLDER1, files1[p_id_raw])
        elif folder_raw == '2' and p_id_raw in files2:
            target_path = os.path.join(FOLDER2, files2[p_id_raw])

        if target_path:
            tasks.append((target_path, bmi_val, KEYWORDS))
            matched_count += 1
        elif i < 5: # 매칭 실패 원인 분석용 로그 (상위 5개)
            print(f"⚠️ 매칭실패 샘플: ID={p_id_raw}, 폴더구분={folder_raw}")

    print(f"🎯 최종 매칭 성공: {matched_count}명 / 총 {len(master)}명")
    
    if not tasks:
        return pd.DataFrame()

    results = []
    with ProcessPoolExecutor() as executor:
        futures = [executor.submit(process_single_patient, t) for t in tasks]
        for f in tqdm(as_completed(futures), total=len(futures), desc="전체 데이터 분석 중"):
            res = f.result()
            if res: results.append(res)
    return pd.DataFrame(results)

if __name__ == '__main__':
    df_final = get_bmi_data()
    
    if not df_final.empty:
        # 데이터 정제 및 그룹화
        df_final['BMI'] = pd.to_numeric(df_final['BMI'], errors='coerce')
        df_final = df_final.dropna(subset=['BMI', 'Duration_Hours'])
        
        # BMI 카테고리화
        def categorize_bmi(bmi):
            if bmi < 18.5: return '저체중(<18.5)'
            elif bmi < 25: return '정상(18.5-24.9)'
            elif bmi < 30: return '과체중(25-29.9)'
            else: return '비만(≥30)'

        df_final['BMI_Group'] = df_final['BMI'].apply(categorize_bmi)
        bmi_order = ['저체중(<18.5)', '정상(18.5-24.9)', '과체중(25-29.9)', '비만(≥30)']
        df_final['BMI_Group'] = pd.Categorical(df_final['BMI_Group'], categories=bmi_order, ordered=True)

        # 5. 시각화 및 통계
        plt.figure(figsize=(12, 7))
        kmf = KaplanMeierFitter()
        
        for name, group in df_final.groupby('BMI_Group', observed=True):
            kmf.fit(group['Duration_Hours'], group['Event'], label=f"{name} (n={len(group)})")
            kmf.plot_survival_function(ci_show=False)

        

        # Log-rank Test
        results = multivariate_logrank_test(df_final['Duration_Hours'], df_final['BMI_Group'], df_final['Event'])
        
        plt.title('BMI 그룹별 생존분석', fontsize=14)
        plt.xlabel('시간 (Hours)')
        plt.ylabel('생존 확률')
        plt.legend(loc='lower left')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.show()
        
        print(f"\n✅ 분석 결과 요약:\n{df_final['BMI_Group'].value_counts().sort_index()}")
    else:
        print("❌ 분석할 데이터가 없습니다. 매칭 과정을 확인하세요.")