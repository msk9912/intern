# -*- coding: utf-8 -*-
"""
Created on Tue Jan 27 17:52:20 2026

@author: 1
"""

import pandas as pd
import numpy as np

# 1. 환경 설정
input_file = 'C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭2/sequence_case.csv'      # 원본 CSV 파일명
output_80 = 'C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭2/train_case.csv' # 80% 저장할 파일명
output_20 = 'C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭2/test_case.csv'  # 20% 저장할 파일명

def split_large_csv_safely(input_path, out80, out20):
    print("📂 데이터를 읽는 중...")
    # 1. 일단 전체를 읽어옵니다 (수십만 행 정도는 CSV로 읽을 때 메모리에서 버팁니다)
    df = pd.read_csv(input_path)
    
    # 2. 행 인덱스만 무작위로 섞기
    print("🔄 랜덤 셔플링 중...")
    indices = np.random.permutation(len(df))
    
    # 3. 분할 지점 설정
    split_idx = int(len(df) * 0.8)
    
    # 4. 인덱스 기준으로 데이터 분할
    train_indices = indices[:split_idx]
    test_indices = indices[split_idx:]
    
    # 5. CSV로 저장 (가장 빠르고 메모리 효율적)
    print(f"💾 80% 데이터 저장 중... ({len(train_indices):,} 행)")
    df.iloc[train_indices].to_csv(out80, index=False, encoding='utf-8-sig')
    
    print(f"💾 20% 데이터 저장 중... ({len(test_indices):,} 행)")
    df.iloc[test_indices].to_csv(out20, index=False, encoding='utf-8-sig')
    
    print("\n✅ 모든 작업이 완료되었습니다!")

if __name__ == '__main__':
    split_large_csv_safely(input_file, output_80, output_20)