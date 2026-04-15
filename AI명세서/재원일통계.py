# -*- coding: utf-8 -*-
"""
Created on Wed Jan 21 15:08:06 2026

@author: 1
"""


import pandas as pd
import os
from datetime import datetime
import matplotlib.pyplot as plt
from natsort import natsorted




def get_patient_times(folder_path, extension):
    results = [] # 딕셔너리를 담을 리스트로 변경
    files = [f for f in os.listdir(folder_path) if f.lower().endswith(extension)]
    files = natsorted(files)
    
    total_count = len(files)
    print(f"\n총 {total_count}개의 {extension} 파일을 처리합니다.")

    for i, file in enumerate(files, 1):
        if i % 10 == 0 or i == total_count:
            print(f">>> 진행 중: {i}/{total_count} ({file})")
            
        full_path = os.path.join(folder_path, file)
        try:
            df = pd.read_excel(full_path, header=None, engine='openpyxl')
            if df.empty: continue

            # --- [파일명에서 숫자만 추출] ---
            # 예: "환자123.xlsx" -> 123
            file_name_only = os.path.splitext(file)[0]
            file_num = int(file_name_only)
            # 만약 파일명이 "123.xlsx"처럼 숫자만 있다면 int(file_name_only)도 가능합니다.

            # 1. 날짜 데이터 추출
            def to_str(val): return str(val).strip().split(' ')[0]
            s_date = to_str(df.iloc[0, 3])
            e_date = to_str(df.iloc[0, -1])
            
            # 2. datetime 객체 변환
            fmt = "%Y-%m-%d"
            start_dt = datetime.strptime(s_date, fmt)
            end_dt = datetime.strptime(e_date, fmt)

            # 3. 경과 일수 계산
            elapsed_days = (end_dt - start_dt).days + 1
            
            # --- [결과를 딕셔너리로 저장] ---
            results.append({
                '파일번호': file_num,
                '경과일수': elapsed_days
            })

        except Exception as e:
            print(f"파일 처리 오류 ({file}): {e}")
            
    # 리스트를 데이터프레임으로 변환하여 반환
    return pd.DataFrame(results)



folder1 = "C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년병합2"
folder2 = "C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/23_24년병합"



# 1. 각각의 결과를 데이터프레임으로 받기
df1 = get_patient_times(folder1, '.xlsx')
df2 = get_patient_times(folder2, '.xlsx')

# 2. 두 데이터프레임을 위아래로 합치기 (이게 정답입니다!)
# ignore_index=True를 주면 인덱스 번호가 0부터 새로 매겨집니다.
all_patient_times = pd.concat([df1, df2], axis=0, ignore_index=True)

# 3. 엑셀로 저장하기
# 이미 데이터프레임이므로 Series로 변환할 필요가 없습니다.
all_patient_times.to_excel("C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/ICU재원일수.xlsx", index=False)

print("저장이 완료되었습니다!")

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

# --- 히스토그램 그리기 ---
plt.figure(figsize=(8, 10))
plt.hist(all_patient_times, bins=range(0, 70, 10), color='skyblue', edgecolor='black', alpha=0.7)
plt.title('재원일 분포', fontsize=15)
plt.xlabel('재원일', fontsize=12)
plt.ylabel('인원수', fontsize=12)
plt.grid(axis='y', linestyle='--', alpha=0.7)

# 한글 폰트가 필요하다면 아래 주석 해제 (Windows 기준)
# plt.rcParams['font.family'] = 'Malgun Gothic'

plt.show()



