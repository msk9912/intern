# -*- coding: utf-8 -*-
"""
Created on Thu Feb 12 14:23:08 2026

@author: rladb
"""

import pandas as pd

# 1. 엑셀 파일 불러오기
# 'data.xlsx'를 실제 파일명으로 바꾸세요.
input_file = 'C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/ECG/SPL_try.xlsx' 
output_file = 'C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/ECG/SPL_label.xlsx'

# 엑셀 읽기 (첫 번째 시트 기준)
df = pd.read_excel(input_file)

# 2. 라벨링 함수 정의 (수치 범위는 본인의 데이터에 맞게 수정하세요)
def assign_label(spl_value):
    # 예시 범위 (원하시는 수치로 직접 수정하세요)
    if spl_value < 5.6:      
        return 0
    elif 5.6 <= spl_value <= 7.0:  
        return 1
    else:                    
        return 2

# 3. 2열 데이터를 기준으로 3열 생성
# df.iloc[:, 1]은 2번째 열(Index 1)을 의미합니다.
# 만약 엑셀에 컬럼명(헤더)이 있다면 df['컬럼명']으로 써도 됩니다.
df['Label'] = df.iloc[:, 1].apply(assign_label)

# 4. 새로운 엑셀 파일로 저장
df.to_excel(output_file, index=False)

print(f"✅ 라벨링 완료! '{output_file}' 파일이 생성되었습니다.")