# -*- coding: utf-8 -*-
"""
Created on Thu Jan 29 15:07:35 2026

@author: 1
"""

import pandas as pd
import os
import re
import matplotlib.pyplot as plt
from lifelines import KaplanMeierFitter
from concurrent.futures import ProcessPoolExecutor, as_completed
from tqdm import tqdm  # 진행바 라이브러리 추가
import platform

# 폰트 설정 (Windows 기준)
if platform.system() == 'Windows':
    plt.rc('font', family='Malgun Gothic')
elif platform.system() == 'Darwin': # Mac
    plt.rc('font', family='AppleGothic')

# 마이너스 기호(-) 깨짐 방지
plt.rcParams['axes.unicode_minus'] = False

# --- 설정값 ---
KEYWORDS = ["사망", "asystol", "expire"]
SET1_EXCEL = r'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/2023-2024 ICU 명단(필터링).xlsx'
SET1_FOLDER = r'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/23_24년병합'
SET2_EXCEL = r'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/ICU명단(2025.05까지)필터링.xls'
SET2_FOLDER = r'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년병합2'


# 엑셀에서 나이 정보가 들어있는 열 번호 (0부터 시작, 예: 5번째 열이면 4)
AGE_COL_IDX = 3 

# --- 핵심 로직: 개별 환자 데이터 처리 ---
def process_single_patient(args):
    file_path, age, keywords = args
    try:
        # 엔진 고정 및 로드
        pdf = pd.read_excel(file_path, header=None, engine='openpyxl')
        
        # 4행(index 3)에서 키워드 포함 여부 확인 (이벤트 발생 여부)
        row_4_str = " ".join(pdf.iloc[3, :].fillna('').astype(str)).lower()
        event = 1 if any(kw.lower() in row_4_str for kw in keywords) else 0
        
        # 시간 계산 (시작 시점 vs 종료 시점)
        last_col = pdf.shape[1] - 1
        start_dt = pd.to_datetime(f"{pdf.iloc[0, 3]} {pdf.iloc[2, 3]}")
        end_dt = pd.to_datetime(f"{pdf.iloc[0, last_col]} {pdf.iloc[2, last_col]}")
        
        duration_hours = (end_dt - start_dt).total_seconds() / 3600
        
        if duration_hours >= 0:
            return {'Age': age, 'Duration_Hours': duration_hours, 'Event': event}
    except Exception:
        pass
    return None

def get_data_with_progress():
    configs = [(SET1_EXCEL, SET1_FOLDER), (SET2_EXCEL, SET2_FOLDER)]
    tasks = []
    
    # 1. 작업 리스트 구성
    for excel_path, folder_path in configs:
        if not os.path.exists(excel_path) or not os.path.exists(folder_path):
            print(f"⚠️ 경로를 찾을 수 없음: {excel_path} 또는 {folder_path}")
            continue
        
        master = pd.read_excel(excel_path)
        id_col = master.columns[0]
        age_col = master.columns[AGE_COL_IDX]
        
        # 폴더 내 파일 매핑 (숫자만 추출하여 ID 매칭)
        file_map = {re.sub(r'[^0-9]', '', f): f for f in os.listdir(folder_path) if f.endswith(('.xlsx', '.xls'))}
        
        for _, row in master.iterrows():
            p_id = re.sub(r'[^0-9]', '', str(row[id_col]))
            if p_id in file_map:
                f_path = os.path.join(folder_path, file_map[p_id])
                tasks.append((f_path, row[age_col], KEYWORDS))

    # 2. 멀티프로세싱 실행
    results = []
    print(f"🚀 분석 시작 (총 {len(tasks)}개 파일)")
    
    with ProcessPoolExecutor() as executor:
        futures = [executor.submit(process_single_patient, task) for task in tasks]
        
        for future in tqdm(as_completed(futures), total=len(futures), desc="Processing Patients"):
            res = future.result()
            if res:
                results.append(res)
            
    return pd.DataFrame(results)

# --- 메인 실행부 ---
if __name__ == '__main__':
    df_final = get_data_with_progress()

    if not df_final.empty:
        # 1. 나이 데이터를 숫자형으로 변환 (숫자가 아닌 값은 NaN이 됨)
        df_final['Age'] = pd.to_numeric(df_final['Age'], errors='coerce')
        
        # 2. [필수] 나이 정보가 없는(NaN) 행을 먼저 삭제하여 에러 방지
        df_final = df_final.dropna(subset=['Age'])
        
        # 3. 10대 제외
        df_final = df_final[~((df_final['Age'] >= 10) & (df_final['Age'] < 20))]
        
        # 4. 나이대(Age_Group) 컬럼 생성
        # 이제 Age에 NaN이 없으므로 안전하게 정수 변환이 가능합니다.
        df_final['Age_Group'] = (df_final['Age'] // 10 * 10).astype(int).astype(str) + "대"
        
        # 5. 정렬 순서 강제 지정 (20대 ~ 100대)
        age_order = [f"{i}대" for i in range(20, 110, 10)]
        df_final['Age_Group'] = pd.Categorical(df_final['Age_Group'], categories=age_order, ordered=True)
        
        # 6. 그래프 그리기
        plt.figure(figsize=(12, 8))
        kmf = KaplanMeierFitter()
        
        # 정렬된 순서대로 그룹화 (observed=True로 데이터 있는 그룹만 표시)
        for name, group in df_final.groupby('Age_Group', observed=True):
            kmf.fit(group['Duration_Hours'], group['Event'], label=name)
            kmf.plot_survival_function(ci_show=False) # 그룹이 많으므로 선만 표시
    
        plt.title('나이대별 생존곡선 분석 (20대-100대)', fontsize=15)
        plt.xlabel('시간 (Hours)', fontsize=12)
        plt.ylabel('생존 확률', fontsize=12)
        
        # 범례를 그래프 오른쪽 밖으로 이동
        plt.legend(title="연령대", bbox_to_anchor=(1.05, 1), loc='upper left')
        plt.grid(True, linestyle='--', alpha=0.6)
        plt.tight_layout()
        plt.show()
        
        print(f"\n✅ 최종 {len(df_final)}명 분석 완료.")
    else:
        print("❌ 분석할 데이터가 없습니다.")