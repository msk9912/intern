# -*- coding: utf-8 -*-
"""
Created on Fri Jan 16 16:52:27 2026

@author: 1
"""

import pandas as pd
import glob

import os
import numpy as np
import matplotlib.pyplot as plt

folders = ['C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/23_24년병합',
           'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년병합']
search_word1 = '신장(㎝)'
search_word2 = '체중(㎏)'
target_col_idx = 2  # 3번째 열 (0, 1, 2)
data_start_idx = 2  # 3번째 열부터 검사 (0, 1, 2)

# 최종 결과를 모을 리스트
final_results = []
output_results = []

def my_specific_function(val1, val2, filename):
    """두 행에서 각각 데이터를 찾았을 때만 실행될 함수"""
    print(f"🚀 [함수 실행] 파일명: {filename}")
    print(f"   - {search_word1} 행 데이터: {val1}")
    print(f"   - {search_word2} 행 데이터: {val2}")
    # 여기에 실제 수행할 작업을 작성하세요.
    val1 /= 100
    raw_result = val2 / (val1 * val1) 
    final_val = round(raw_result, 1)
    print(val1, val2, final_val)
    return final_val

count = 0

for folder in folders:
    file_list = glob.glob(os.path.join(folder, '*.xlsx'))
    
    for file in file_list:
        try:
            df = pd.read_excel(file)
            
            # 각 단어별로 찾은 데이터를 저장할 변수 초기화
            val1 = None
            val2 = None

            # --- 1. 첫 번째 단어(word1) 행 검색 ---
            # 3번째 열에서 word1과 일치하는 행들 추출
            rows1 = df[df.iloc[:, target_col_idx].astype(str).str.strip() == search_word1]
            for _, row in rows1.iterrows():
                # 4번째 열부터 숫자 찾기
                nums = pd.to_numeric(row.iloc[data_start_idx:], errors='coerce').dropna()
                if not nums.empty:
                    val1 = nums.iloc[0]
                    break # 첫 번째 숫자 찾으면 해당 행 탐색 종료

            # --- 2. 두 번째 단어(word2) 행 검색 ---
            rows2 = df[df.iloc[:, target_col_idx].astype(str).str.strip() == search_word2]
            for _, row in rows2.iterrows():
                # 4번째 열부터 숫자 찾기
                nums = pd.to_numeric(row.iloc[data_start_idx:], errors='coerce').dropna()
                if not nums.empty:
                    val2 = nums.iloc[0]
                    break # 첫 번째 숫자 찾으면 해당 행 탐색 종료

            # --- 3. 두 데이터가 모두 존재(각자 행에서 추출 성공)할 때만 함수 실행 ---
            if val1 is not None and val2 is not None:
                res = my_specific_function(val1, val2, os.path.basename(file))
                final_results.append(res)
                output_results.append((os.path.basename(file), val1, val2, res))
            
            # count += 1
            # if count % 10 == 0:
            #     input("계속하시려면 [Enter] 키를 누르세요... (중단하려면 Ctrl+C)")
            
        except Exception as e:
            print(f"파일 처리 중 오류 발생 ({os.path.basename(file)}): {e}")

# print("-" * 30)
# print(f"전체 처리 완료! 결과 리스트: {final_results}")

# 1. 데이터를 Pandas Series로 변환
data_series = pd.Series(final_results)
# 1. inf를 NaN으로 교체 (np.inf, -np.inf 모두 처리)
data_series = data_series.replace([np.inf, -np.inf], np.nan)
# 2. 기술통계량 계산
stats = data_series.describe().round(2)
# 필요한 통계량만 따로 추출 (추가 계산용)
mean_val = data_series.mean()
median_val = data_series.median()
std_val = data_series.std()


final_df = pd.DataFrame(output_results, columns=['Enrollment', '신장(cm)', '체중(㎏)', 'BMI'])
final_df.to_excel("C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/BMI추출.xlsx", index=False)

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
plt.hist(final_results, bins=range(0, 60, 10), color='skyblue', edgecolor='black', alpha=0.7)
plt.title('LOS 분포', fontsize=15)
plt.xlabel('LOS', fontsize=12)
plt.ylabel('인원수', fontsize=12)
plt.grid(axis='y', linestyle='--', alpha=0.7)

# 한글 폰트가 필요하다면 아래 주석 해제 (Windows 기준)
# plt.rcParams['font.family'] = 'Malgun Gothic'

plt.show()
