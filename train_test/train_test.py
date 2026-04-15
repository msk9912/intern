# -*- coding: utf-8 -*-
"""
Created on Wed Jan 28 14:28:16 2026

@author: 1
"""

import pandas as pd
import numpy as np

# 설정
input_files = ['C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭2/test_case.csv',
               'C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭2/test_control.csv']
output_file = 'C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭2/test.csv'
chunk_size = 100000  # 한 번에 처리할 행 수 (메모리에 따라 조절 가능)

# 1. 일단 모든 데이터를 하나의 CSV로 빠르게 합치기 (섞기 전)
first_file = True
for file in input_files:
    # chunksize를 지정하면 TextFileReader 객체를 반환하여 메모리를 아낍니다.
    for chunk in pd.read_csv(file, chunksize=chunk_size):
        chunk.to_csv(output_file, mode='a', index=False, header=first_file)
        first_file = False
    print(f"{file} 합치기 완료")

# 2. 합쳐진 대용량 파일 랜덤하게 섞기
# 파일이 너무 커서 메모리에 다 안 올라갈 경우를 대비한 전략
print("데이터 섞는 중... (이 과정은 메모리를 점유합니다)")
full_df = pd.read_csv(output_file)
shuffled_df = full_df.sample(frac=1).reset_index(drop=True)

# 3. 최종 저장 (기존 파일을 덮어쓰기)
shuffled_df.to_csv(output_file, index=False)
print("🎊 모든 작업이 성공적으로 완료되었습니다!")