# -*- coding: utf-8 -*-
"""
Created on Thu Jan 22 17:48:31 2026

@author: 1
"""

import pandas as pd

def process_excel_merge(file_path, output_name="최종_합계_결과.xlsx"):
    try:
        # 1. 엑셀 파일 로드
        df = pd.read_excel(file_path, header=None)

        # 2. 열 위치 지정 (3열은 index 2, 4열은 index 3)
        col_c = df.columns[2] # 참조_정보
        col_d = df.columns[3] # 합산할 숫자 데이터

        # 3. 데이터 타입을 숫자로 강제 변환 (문자가 섞여있으면 계산이 안 되므로)
        df[col_d] = pd.to_numeric(df[col_d], errors='coerce')

        # 4. 🔥 핵심: C열 기준으로 그룹화하여 D열의 숫자들을 모두 더하기(sum)
        final_df = df.groupby(col_c)[col_d].sum().reset_index()

        # 5. 열 이름 정리
        final_df.columns = ['참조_정보', '합계_결과']

        # 6. 저장
        final_df.to_excel(output_name, index=False)
        
        print(f"✅ 합계 계산 완료! 파일: {output_name}")

    except Exception as e:
        print(f"❌ 오류 발생: {e}")

# --- 실행부 ---
if __name__ == "__main__":
    # 처리하고 싶은 엑셀 파일 경로를 입력하세요.
    target_file = "C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/LOS정보.xlsx" 
    process_excel_merge(target_file)