# -*- coding: utf-8 -*-
"""
Created on Wed Jan 21 13:56:01 2026

@author: 1
"""

import pandas as pd
import re

def merge_excel_files_vertically(input_file1, inputfile2, output_file):
    # 폴더 내 엑셀 파일 목록

    df1 = pd.read_csv(input_file1, header=None, dtype=str)
    df2 = pd.read_csv(input_file2, header=None, dtype=str)


    merged_df = df1
    
    
    merged_df = pd.concat(
        [merged_df, df2.iloc[1:]],
        axis=0,
        ignore_index=True
    )

    

    merged_df.columns = merged_df.iloc[0]
    merged_df = merged_df[1:]
    merged_df.reset_index(drop=True, inplace=True)
    merged_df.to_csv(output_file, index=False)
    print(f"병합 완료! 파일 저장: {output_file}")



input_file1 = "C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭2/sequence_case.csv"
input_file2 = "C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭2/sequence_control.csv"
output_file = "C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭2/sequence_case_control.csv"

merge_excel_files_vertically(input_file1, input_file2, output_file)
