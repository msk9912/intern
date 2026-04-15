# -*- coding: utf-8 -*-
"""
Created on Fri Jan 23 17:44:57 2026

@author: 1
"""

import pandas as pd

# --- [설정 구간] ---
file_main = 'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/중환자실25년.xlsx'  # 방금 만든 정제된 파일
file_ref = 'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/ICU명단(2025.05까지)필터링.xls'        # 정보를 가져올 다른 엑셀 파일
output_file = 'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/중환자실25년종합.xlsx'

def to_clean_str(series):
    """숫자/문자 섞인 데이터를 소수점 없는 문자열로 통일"""
    # 1. 숫자로 변환 시도 (실수형 .0 발생 방지)
    nums = pd.to_numeric(series, errors='coerce')
    # 2. 정수라면 소수점 제거, 아니라면 원본 유지하며 공백 제거
    return series.astype(str).str.replace(r'\.0$', '', regex=True).str.strip()

def final_process():
    try:
        print("데이터를 불러오는 중...")
        df_main = pd.read_excel(file_main)
        df_ref = pd.read_excel(file_ref, skiprows=4)

        id_col = df_main.columns[0]
        col_2nd = df_main.columns[1]
        col_3rd = df_main.columns[2]

        # --- [핵심] 비교 데이터 전처리 ---
        # 양쪽 파일의 ID를 모두 '소수점 없는 문자열'로 강제 변환
        clean_main_ids = to_clean_str(df_main[id_col])
        clean_ref_ids = to_clean_str(df_ref.iloc[:, 0])

        # 1. 중복 판단용 마스크 생성 (이미 있는 값은 제외)
        missing_mask = ~clean_ref_ids.isin(clean_main_ids)
        df_missing = df_ref[missing_mask.values].copy()

        if not df_missing.empty:
            new_rows = pd.DataFrame({
                id_col: df_missing.iloc[:, 0],
                col_2nd: df_missing.iloc[:, 12],
                col_3rd: df_missing.iloc[:, 11]
            })
            
            # 2. 합치기
            final_df = pd.concat([df_main, new_rows], ignore_index=True)
            
            # 3. [안전장치] 합친 후 다시 한번 전체 중복 제거
            # ID 열을 깨끗하게 만든 후 중복 행 삭제
            final_df[id_col] = to_clean_str(final_df[id_col])
            final_df = final_df.drop_duplicates(subset=[id_col], keep='first')
            
            print(f"-> 중복 제외, {len(final_df) - len(df_main)}개의 데이터가 추가되었습니다.")
        else:
            final_df = df_main.copy()
            final_df[id_col] = to_clean_str(final_df[id_col])
            print("-> 추가할 데이터가 없습니다.")

        # 4. 숫자 순서 정렬 (1, 2, 3...)
        final_df['sort_key'] = pd.to_numeric(final_df[id_col], errors='coerce')
        final_df = final_df.sort_values(by='sort_key').drop(columns=['sort_key']).reset_index(drop=True)

        # 최종 저장
        final_df.to_excel(output_file, index=False)
        print(f"✅ 작업 완료: {output_file} (총 {len(final_df)}행)")

    except Exception as e:
        print(f"⚠️ 오류 발생: {e}")

if __name__ == "__main__":
    final_process()