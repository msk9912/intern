# -*- coding: utf-8 -*-
"""
Created on Wed Jan 28 15:49:34 2026

@author: 1
"""

import pandas as pd
import numpy as np

# 1. 데이터 로드
df = pd.read_csv('C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭2/train.csv')


# 2. 라벨 분리 (마지막 열 기준)
df_0 = df[df.iloc[:, -1].astype(str) == '0']
df_1 = df[df.iloc[:, -1].astype(str) == '1']

# 3. 라벨 0 언더샘플링 (50%)
df_0_reduced = df_0.sample(frac=0.5, random_state=42)
target_count = len(df_0_reduced)

# 4. 라벨 1 어그멘테이션
needed_count = target_count - len(df_1)

if needed_count > 0:
    # 부족한 만큼 원본에서 복사본 생성
    base_for_aug = df_1.sample(n=needed_count, replace=True).copy()
    
    # 정수형 컬럼만 선택 (마지막 열인 라벨 제외)
    numeric_cols = base_for_aug.select_dtypes(include=[np.number]).columns[:-1]
    
    for col in numeric_cols:
        # 해당 컬럼의 변화 폭(표준편차)을 기준으로 정수 노이즈 생성
        std = df_1[col].std()
        
        # std가 너무 작으면(0이면) 노이즈를 주지 않음
        if std > 0:
            # -1, 0, 1 처럼 정수 범위에서 무작위 값을 더함
            # std * 0.1 정도로 범위를 설정하여 너무 튀지 않게 조절
            noise_range = max(1, int(std * 0.1))
            noise = np.random.randint(-noise_range, noise_range + 1, size=len(base_for_aug))
            
            base_for_aug[col] = base_for_aug[col] + noise
            
            # 음수가 나오면 안 되는 데이터라면 최소값 0으로 보정
            base_for_aug[col] = base_for_aug[col].clip(lower=0)
            
    # 정수형으로 다시 확실히 변환
    base_for_aug[numeric_cols] = base_for_aug[numeric_cols].astype(int)
    
    df_1_augmented = pd.concat([df_1, base_for_aug], ignore_index=True)
else:
    df_1_augmented = df_1

# 5. 최종 결합 및 랜덤 셔플
final_df = pd.concat([df_0_reduced, df_1_augmented], ignore_index=True)
final_df = final_df.sample(frac=1).reset_index(drop=True)

# 6. 저장
final_df.to_csv('C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭2/under_augment.csv', index=False)
print(f"✅ 최종 라벨 0: {len(df_0_reduced):,}개 / 라벨 1: {len(df_1_augmented):,}개")