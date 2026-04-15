# -*- coding: utf-8 -*-
"""
Created on Wed Jan 21 16:06:30 2026

@author: 1
"""

import pandas as pd
import os

# [수정된 함수] 열 이름이 달라도 유연하게 처리하도록 변경
def merge_and_clean_final(df):
    if df.empty:
        return df

    # 1. C열(참조_정보)과 D열(실제 데이터) 위치 파악
    # merge된 결과에서 '중복데이터' 열 외에 타 파일에서 온 첫 번째 열을 C열로 간주합니다.
    # 여기서는 안전하게 '0열_데이터_번호'를 C열로, 그 다음 열을 D열로 가정하거나 
    # 특정 열 이름을 지정해야 합니다.
    
    # 타 파일 데이터 중 첫 번째 열 이름을 가져옵니다.
    # final_lookup의 구조: [중복데이터, 0열_데이터_번호, 타파일열1, 타파일열2...]
    target_info_col = df.columns[2] # 타 파일의 실제 데이터가 들어있는 열 (D열 역할)

    # 2. 💡 C열(0열_데이터_번호) 기준으로 그룹화하여 D열 데이터를 '+'로 합치기
    summary_df = df.groupby('0열_데이터_번호')[target_info_col].apply(
        lambda x: '+'.join(map(str, x.dropna()))
    ).reset_index()

    # 3. 열 이름 정리
    summary_df.columns = ['참조_정보', '합산_데이터']
    return summary_df


def run_process():
    try:
        # --- 1. 파일 로드 ---
        # 경로를 실제 파일 위치로 수정하세요.
        df1 = pd.read_excel("C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/2023-2024 ICU 명단(필터링).xlsx") 
        df2 = pd.read_excel("C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/ICU명단(2025.05까지)필터링.xls")
        other_file_path = "C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/LOS정보.xlsx"

        # --- 2. 데이터 준비 및 폴더 번호 부여 ---
        temp_df1 = df1.copy()
        temp_df1['폴더'] = 1

        temp_df2 = df2.iloc[4:].copy() # 5행부터 데이터 시작
        temp_df2['폴더'] = 2

        target_col = "Duplicate_Value" # 중복 검사할 숫자 열
        info_col = "Source_Info"      # 파일명 숫자가 있는 열

        # 열 이름 통일 (0번 열: 파일명, 1번 열: 시간/데이터)
        temp_df1.rename(columns={temp_df1.columns[0]: info_col, temp_df1.columns[1]: target_col}, inplace=True)
        temp_df2.rename(columns={temp_df2.columns[0]: info_col, temp_df2.columns[1]: target_col}, inplace=True)

        # --- 3. 데이터 통합 및 중복 추출 ---
        combined_df = pd.concat([
            temp_df1[['폴더', info_col, target_col]], 
            temp_df2[['폴더', info_col, target_col]]
        ], ignore_index=True)

        # 숫자 변환 및 결측치 제거
        combined_df[target_col] = pd.to_numeric(combined_df[target_col], errors='coerce').astype('Int64')
        combined_df = combined_df.dropna(subset=[target_col])

        # 중복된 값 찾기
        duplicates = combined_df[combined_df.duplicated(subset=[target_col], keep=False)]

        if duplicates.empty:
            print("✅ 중복된 데이터가 없습니다.")
            return

        # 폴더와 파일명을 묶어서 그룹화 (예: "1|101")
        duplicates['combined'] = duplicates['폴더'].astype(str) + "|" + duplicates[info_col].astype(str)
        summary_df = duplicates.groupby(target_col)['combined'].apply(lambda x: ', '.join(x)).reset_index()
        summary_df.columns = ['중복데이터', '원본_리스트']

        # --- 4. 타 파일 매칭 (Explode & Merge) ---
        df_other = pd.read_excel(other_file_path)
        
        # 매칭을 위한 키 정제 (공백 제거, 소수점 제거)
        summary_df['split_list'] = summary_df['원본_리스트'].str.split(',')
        exploded_df = summary_df.explode('split_list')
        
        # "1|101"에서 "101"만 추출하여 매칭 키로 사용
        exploded_df[['f_id', 'f_name']] = exploded_df['split_list'].str.strip().str.split('|', expand=True)
        exploded_df['match_key'] = exploded_df['f_name'].str.replace('.0', '', regex=False).str.strip()
        
        # 타 파일의 0열 키 정제
        df_other['other_key'] = df_other.iloc[:, 0].astype(str).str.replace('.0', '', regex=False).str.strip()

        # 데이터 병합
        final_lookup = pd.merge(
            exploded_df[['중복데이터', 'f_id', 'f_name', 'match_key']], 
            df_other, 
            left_on='match_key', 
            right_on='other_key', 
            how='inner'
        )

        # --- 5. 최종 요약 및 저장 ---
        if not final_lookup.empty:
            # C열 기준으로 D열 합치기 함수 호출
            final_output = merge_and_clean_final(final_lookup)
            
            output_name = "최종_요약_리스트.xlsx"
            final_output.to_excel(output_name, index=False)
            
            print(f"✅ 작업 완료! 저장 파일: {output_name}")
            print("\n[결과 샘플]")
            print(final_output.head())
        else:
            print("⚠️ 매칭된 데이터가 없습니다. 타 파일의 0열과 파일 번호 형식을 확인하세요.")

    except Exception as e:
        print(f"❌ 오류 발생: {e}")

