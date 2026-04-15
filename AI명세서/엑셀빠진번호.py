# -*- coding: utf-8 -*-
"""
Created on Thu Jan 29 17:47:20 2026

@author: 1
"""

import pandas as pd

# 엑셀 파일 로드 (파일 경로와 시트명을 확인하세요)
df = pd.read_excel('C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/중환자실25년종합.xlsx')

# 1열(0번 인덱스) 선택
# 만약 컬럼명이 있다면 df['컬럼명']으로 써주세요.
existing_numbers = df.iloc[:, 0].dropna().astype(int).unique()

# 1. 실제 데이터의 시작번호부터 끝번호까지 연속된 리스트 생성
start = min(existing_numbers)
end = max(existing_numbers)
full_range = set(range(start, end + 1))

# 2. 전체 범위에서 실제 있는 번호를 제외 (차집합)
missing_numbers = sorted(list(full_range - set(existing_numbers)))

print(f"총 {len(missing_numbers)}개의 번호가 빠졌습니다.")
print("빠진 번호 목록:", missing_numbers)

# 결과를 엑셀로 저장하고 싶다면
# pd.DataFrame(missing_numbers, columns=['Missing_Number']).to_excel('missing.xlsx', index=False)