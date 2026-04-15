# -*- coding: utf-8 -*-
"""
Created on Fri Jan 23 16:40:05 2026

@author: 1
"""

import pandas as pd

def filter_by_keywords(input_file, target_column, keywords, output_file):
    # 1. 데이터 불러오기
    df = pd.read_excel(input_file)
    
    # 결과를 저장할 ExcelWriter 객체 생성
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        print(f"--- 키워드 추출 결과 (열: {target_column}) ---")
        
        for word in keywords:
            # 2. 키워드가 포함된 행 필터링 (NaN 값 제외, 대소문자 무시)
            filtered_df = df[df[target_column].str.contains(word, na=False, case=False)]
            
            # 3. 콘솔에 개수 출력
            count = len(filtered_df)
            print(f"키워드 '{word}': {count}개 발견")
            
            # 4. 결과가 있을 경우 시트별로 저장
            if count > 0:
                # 시트 이름에 쓸 수 없는 특수문자 제거 (필요시)
                sheet_name = word[:31] 
                filtered_df.to_excel(writer, sheet_name=sheet_name, index=False)
            else:
                print(f"  -> '{word}'에 해당하는 데이터가 없어 시트를 생성하지 않습니다.")

# --- 설정값 ---
target_file = 'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/event23_24년.xlsx'      # 읽을 파일명
target_col = 'Event'           # 검색할 열 이름
search_words = ['EICU', 'MICU', 'NSICU', 'SICU']  # 찾고 싶은 키워드 리스트
output_result = 'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/중환자실23_24년.xlsx' # 저장할 파일명

filter_by_keywords(target_file, target_col, search_words, output_result)
print(f"\n모든 작업이 완료되었습니다. 결과 파일: {output_result}")