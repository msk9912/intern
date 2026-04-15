# -*- coding: utf-8 -*-
"""
Created on Fri Jan 23 13:13:54 2026

@author: 1
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# 1. 엑셀 파일 불러오기
# usecols="B"를 통해 B열만 선택해서 가져옵니다.
df = pd.read_excel('C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/LOS_환자통합.xlsx', usecols="B")
column_name = df.columns[0]  # B열의 컬럼명 저장

# 2. 기술 통계 계산
# describe() 함수는 개수, 평균, 표준편차, 최솟값, 사분위수, 최댓값을 한 번에 보여줍니다.
stats = df.describe().round(2)

print("--- B열 기술 통계 결과 ---")
print(stats)

plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

# # 2. 히스토그램 그리기
# plt.figure(figsize=(10, 6))
# # plt.figure(figsize=(8, 10))
# # plt.hist(df[column_name], bins=range(0, 1500, 100), color='skyblue', edgecolor='black')
# max_days = int(df.max())
# plt.hist(df[column_name], bins=range(0, max_days + 10, 100), color='skyblue', edgecolor='black', alpha=0.7)


# 2. 그래프 스타일 설정 및 생성
plt.figure(figsize=(12, 4))
sns.boxplot(x=df[column_name], color='lightgreen')

# 3. 그래프 꾸미기
plt.title('환자별 LOS')
plt.xlabel('LOS (시간)')
# plt.xlabel('LOS (시간)')
# plt.ylabel('환자 수 (명)')
plt.grid(axis='x', alpha=0.75)

# 4. 그래프 출력
plt.show()