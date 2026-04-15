# -*- coding: utf-8 -*-
"""
Created on Tue Jan 27 14:24:34 2026

@author: 1
"""

import pandas as pd
import os
from datetime import datetime
import matplotlib.pyplot as plt
from natsort import natsorted
import seaborn as sns


def get_patient_times(folder_path, extension):
    times = []
    files = [f for f in os.listdir(folder_path) if f.lower().endswith(extension)]
    files = natsorted(files)
    
    total_count = len(files)
    print(f"\n총 {total_count}개의 {extension} 파일을 처리합니다.")

    # for file in files:
    for i, file in enumerate(files, 1):
        # 10개마다 혹은 매 파일마다 진행 상황 출력
        if i % 10 == 0 or i == total_count:
            print(f">>> 진행 중: {i}/{total_count} ({file})")
        full_path = os.path.join(folder_path, file)
        try:
            # header=None으로 읽기 (iloc[0, 2] 기준)
            df = pd.read_excel(full_path, header=None)

            if df.empty: continue

            # 1. 데이터 추출 (시작/끝 날짜와 시간)
            # 데이터가 datetime 객체일 수도, 문자열일 수도 있으므로 str()로 변환 후 처리
            def to_str(val): return str(val).strip().split(' ')[0] # 시간 포함된 경우 날짜만 추출

            s_date, s_time = to_str(df.iloc[0, 3]), str(df.iloc[2, 3]).strip()
            e_date, e_time = to_str(df.iloc[0, -1]), str(df.iloc[2, -1]).strip()
            
            # 2. datetime 객체 변환
            # 초(second) 정보가 포함되어 있을 경우를 대비해 %H:%M:%S 등 유연하게 처리 필요할 수 있음
            fmt = "%Y-%m-%d %H:%M"
            start_dt = datetime.strptime(f"{s_date} {s_time}", fmt)
            end_dt = datetime.strptime(f"{e_date} {e_time}", fmt)

            # 3. 경과 시간 계산 (시간 단위, 정수)
            elapsed = end_dt - start_dt
            patient_time = int(elapsed.total_seconds() / 3600)
            
            times.append(patient_time)
            
            

        except Exception as e:
            print(f"파일 처리 오류 ({file}): {e}")
            
    return times



folder1 = "C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/23_24년control"
folder2 = "C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년control"



# 두 폴더의 결과 리스트 합치기
all_patient_times = get_patient_times(folder1, '.xlsx') + get_patient_times(folder2, '.xlsx')

# 1. 데이터를 Pandas Series로 변환
data_series = pd.Series(all_patient_times)

# 2. 기술통계량 계산
stats = data_series.describe().round(2)
# 필요한 통계량만 따로 추출 (추가 계산용)
mean_val = data_series.mean()
median_val = data_series.median()
std_val = data_series.std()

# 3. 결과 출력 (깔끔하게)
print("="*30)
print("       기술통계 결과")
print("="*30)
print(stats) 
# count(개수), mean(평균), std(표준편차), min, 25%, 50%(중앙값), 75%, max 출력됨
print("="*30)


plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

# # --- 히스토그램 그리기 ---
# plt.figure(figsize=(8, 10))
# plt.hist(all_patient_times, bins=range(0, 1500, 100), color='skyblue', edgecolor='black', alpha=0.7)
# plt.title('control군 LOS 분포', fontsize=15)
# plt.xlabel('LOS (시간)', fontsize=12)
# plt.ylabel('환자수 (명)', fontsize=12)
# plt.grid(axis='y', linestyle='--', alpha=0.7)


# plt.figure(figsize=(10, 6))
# # plt.figure(figsize=(8, 10))
# # bins 범위를 데이터에 맞춰 자동 조절 (최대값 기준)
# max_days = int(data_series.max())
# plt.hist(data_series, bins=range(0, max_days + 10, 100), color='skyblue', edgecolor='black', alpha=0.7)
# # plt.hist(data_series, bins=range(0, 1500, 100), color='skyblue', edgecolor='black', alpha=0.7)

# 한글 폰트가 필요하다면 아래 주석 해제 (Windows 기준)
# plt.rcParams['font.family'] = 'Malgun Gothic'


plt.figure(figsize=(12, 4))
sns.boxplot(x=data_series, color='lightgreen')

# 3. 그래프 꾸미기
plt.title('환자별 LOS')
plt.xlabel('LOS (시간)')
# plt.xlabel('LOS (시간)')
# plt.ylabel('환자 수 (명)')
plt.grid(axis='x', alpha=0.75)

plt.show()