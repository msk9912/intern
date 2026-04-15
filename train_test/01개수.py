# -*- coding: utf-8 -*-
"""
Created on Wed Jan 28 14:59:57 2026

@author: 1
"""

import csv

file_path = 'C:/Users/1/Desktop/2025 심정지 예측 모델/train_test/train.csv'  # 파일명을 여기에 적어주세요

count_0 = 0
count_1 = 0
total_rows = 0

print(f"'{file_path}' 데이터를 분석하고 있습니다...")

try:
    with open(file_path, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        header = next(reader)  # 헤더(1행) 건너뛰기
        
        for row in reader:
            if not row: continue  
            
            # 마지막 열의 값을 확인 (공백 제거 후 비교)
            label = row[-1].strip()
            
            if label == '0':
                count_0 += 1
            elif label == '1':
                count_1 += 1
            
            total_rows += 1

    print("\n" + "="*30)
    print(f"📂 파일명: {file_path}")
    print(f"✅ 전체 행 수 (헤더 제외): {total_rows:,}")
    print(f"⚪ 라벨 '0'의 개수: {count_0:,}")
    print(f"⚫ 라벨 '1'의 개수: {count_1:,}")
    
    if total_rows > 0:
        ratio_1 = (count_1 / total_rows) * 100
        print(f"📈 1의 비율: {ratio_1:.2f}%")
    print("="*30)

except FileNotFoundError:
    print("❌ 파일을 찾을 수 없습니다. 경로를 다시 확인해주세요.")
except Exception as e:
    print(f"❌ 오류 발생: {e}")