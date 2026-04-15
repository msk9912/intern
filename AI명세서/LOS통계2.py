# -*- coding: utf-8 -*-
"""
Created on Fri Jan 23 13:54:53 2026

@author: 1
"""

import os
import pandas as pd
import seaborn as sns
from datetime import datetime
import matplotlib.pyplot as plt
from natsort import natsorted
from openpyxl import load_workbook
from multiprocessing import Pool, cpu_count

# 한글 폰트 설정
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

# 1. 개별 파일을 처리하는 함수 (병렬 실행용)
def process_patient_file(args):
    folder_path, file = args
    full_path = os.path.join(folder_path, file)
    try:
        # 최적화 모드로 파일 열기
        wb = load_workbook(full_path, read_only=True, data_only=True)
        ws = wb.active
        
        # --- [데이터 추출 로직 수정] ---
        # iloc[0, 3]  -> row 1, col 4
        # iloc[2, 3]  -> row 3, col 4
        # iloc[0, -1] -> row 1, col ws.max_column
        # iloc[2, -1] -> row 3, col ws.max_column
        
        s_date_val = ws.cell(row=1, column=4).value
        s_time_val = ws.cell(row=3, column=4).value
        
        e_date_val = ws.cell(row=1, column=ws.max_column).value
        e_time_val = ws.cell(row=3, column=ws.max_column).value
        wb.close()

        # 날짜만 추출하는 보조 함수
        def to_date_str(val):
            if isinstance(val, datetime):
                return val.strftime("%Y-%m-%d")
            return str(val).strip().split(' ')[0]

        # 시간 포맷 정리 (HH:MM 형태 보장)
        def to_time_str(val):
            return str(val).strip()[:5] # "14:30:00" -> "14:30"

        s_date = to_date_str(s_date_val)
        s_time = to_time_str(s_time_val)
        
        e_date = to_date_str(e_date_val)
        e_time = to_time_str(e_time_val)

        # 2. datetime 객체 변환
        fmt = "%Y-%m-%d %H:%M"
        start_dt = datetime.strptime(f"{s_date} {s_time}", fmt)
        end_dt = datetime.strptime(f"{e_date} {e_time}", fmt)

        # 3. 경과 시간 계산 (시간 단위, 정수)
        elapsed = end_dt - start_dt
        patient_time = int(elapsed.total_seconds() / 3600)
        
        # 파일명 숫자 추출
        file_num = int(''.join(filter(str.isdigit, os.path.splitext(file)[0])))

        return {'파일번호': file_num, '경과시간': patient_time}
        
    except Exception as e:
        return None

# 2. 메인 실행부 (반드시 if __name__ == '__main__': 이 필요함)
if __name__ == '__main__':
    folder1 = "C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년병합2"
    folder2 = "C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/23_24년병합"

    extension = '.xlsx'

    # 파일 목록 취합
    all_files = []
    for fld in [folder1, folder2]:
        if os.path.exists(fld):
            f_list = [(fld, f) for f in os.listdir(fld) if f.lower().endswith(extension)]
            all_files.extend(f_list)

    print(f"🚀 총 {len(all_files)}개 파일 병렬 분석 시작... (코어 {cpu_count()}개 사용)")

    # 멀티프로세싱 가동
    with Pool(processes=cpu_count()) as pool:
        results = pool.map(process_patient_file, all_files)

    # 결과 데이터 정리
    final_data = [r for r in results if r is not None]
    all_patient_times = pd.DataFrame(final_data)
    all_patient_times = all_patient_times.sort_values('파일번호').reset_index(drop=True)

    if not all_patient_times.empty:
        # 엑셀 저장
        # output_file = "C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/ICU재원일수.xlsx"
        # all_patient_times.to_excel(output_file, index=False)
        # print(f"✅ 저장 완료: {output_file}")

        # --- 기술통계 및 그래프 ---
        data_series = all_patient_times['경과시간']
        print("\n" + "="*30)
        print("        기술통계 결과")
        print("="*30)
        print(data_series.describe().round(2))
        print("="*30)

        # 2. 그래프 스타일 설정 및 생성
        plt.figure(figsize=(12, 4))
        sns.boxplot(x=data_series, color='lightgreen')

        # plt.figure(figsize=(10, 6))
        # # plt.figure(figsize=(8, 10))
        # # bins 범위를 데이터에 맞춰 자동 조절 (최대값 기준)
        # max_days = int(data_series.max())
        # plt.hist(data_series, bins=range(0, max_days + 10, 100), color='skyblue', edgecolor='black', alpha=0.7)
        # # plt.hist(data_series, bins=range(0, 1500, 100), color='skyblue', edgecolor='black', alpha=0.7)
        
        plt.title('LOS', fontsize=15)
        plt.xlabel('LOS (시간)', fontsize=12)
        # plt.xlabel('LOS (시간)', fontsize=12)
        # plt.ylabel('환자 수 (명)', fontsize=12)
        plt.grid(axis='x', linestyle='--', alpha=0.5)
        
        plt.show()
        
        
        import pandas as pd

        # 1. 사분위수 계산 (Q1: 25%, Q3: 75%)
        Q1 = data_series.quantile(0.25)
        Q3 = data_series.quantile(0.75)
        IQR = Q3 - Q1
        
        # 2. 이상치 경계값(Fences) 설정
        # 일반 이상치 (1.5 * IQR)
        # lower_15 = Q1 - 1.5 * IQR
        upper_15 = Q3 + 1.5 * IQR
        
        # 극단적 이상치 (3.0 * IQR)
        # lower_30 = Q1 - 3.0 * IQR
        upper_30 = Q3 + 3.0 * IQR
        
        # 3. 결과 출력
        print(f"--- [통계 요약] ---")
        print(f"Q1 (25%): {Q1:.2f}일")
        print(f"Q3 (75%): {Q3:.2f}일")
        print(f"IQR: {IQR:.2f}일")
        print("-" * 20)
        print(f"✅ 일반 이상치 경계 (Q3 + 1.5 IQR): {upper_15:.2f}일 ~ ")
        print(f"🚨 극단 이상치 경계 (Q3 + 3.0 IQR): {upper_30:.2f}일 ~ ")
        
        # 4. 실제 이상치 개수 확인
        # normal_outliers = data_series[(data_series > upper_15) & (data_series <= upper_30)].count()
        normal_outliers = data_series[(data_series > upper_15)].count()
        extreme_outliers = data_series[data_series > upper_30].count()
        
        print("-" * 20)
        print(f"📍 일반 이상치 환자 수: {normal_outliers}명")
        print(f"📍 극단적 이상치 환자 수: {extreme_outliers}명")
    else:
        print("❌ 분석된 데이터가 없습니다.")

