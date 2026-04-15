# -*- coding: utf-8 -*-
"""
Created on Thu Feb 12 16:22:38 2026

@author: rladb
"""

import pandas as pd
import matplotlib.pyplot as plt

# 1. 파일 불러오기 (파일명과 인코딩 주의)
# 한국어가 깨진다면 encoding='cp949'로 변경해 보세요.
df = pd.read_csv('C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/학습데이터/filtered.csv', encoding='utf-8-sig')

# 2. D열 데이터 추출 (4번째 열이 D열이므로 index는 3)
# 만약 열 이름이 있다면 df['성별'] 처럼 직접 이름을 쓸 수 있습니다.
gender_data = df.iloc[:, 3] 

# 3. 수치 요약 (성별 빈도수 계산)
gender_counts = gender_data.value_counts()
print("--- 성별 수치 요약 ---")
print(gender_counts)

# 4. 그래프 그리기 (한글 깨짐 방지 설정)
plt.rcParams['font.family'] = 'Malgun Gothic' # 윈도우용 맑은 고딕
plt.rcParams['axes.unicode_minus'] = False

plt.figure(figsize=(10, 5))

# (1) 막대 그래프
plt.subplot(1, 2, 1)
gender_counts.plot(kind='bar', color=['skyblue', 'pink'])
plt.title('Gender')
plt.xlabel('Gender')
plt.ylabel('Count')

# ⭐ 핵심: x축 글자 똑바로 세우기 (0도)
plt.xticks(rotation=0)


plt.tight_layout()
plt.show()