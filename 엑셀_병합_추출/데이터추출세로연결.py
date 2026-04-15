# -*- coding: utf-8 -*-
"""
Created on Wed Dec 31 17:47:10 2025

@author: 1
"""

import pandas as pd
import os
import re

def merge_excel_files_vertically(folder_path, output_file):
    # 폴더 내 엑셀 파일 목록
    excel_files = sorted([
        f for f in os.listdir(folder_path)
        if f.endswith(".xlsx") or f.endswith(".xls")
    ])

    excel_files = sorted(excel_files, key=extract_number)


    merged_df = None

    for i, file_name in enumerate(excel_files):
        file_path = os.path.join(folder_path, file_name)
        df = pd.read_excel(file_path, header=None, dtype=str)

        if i == 0:
            # 첫 번째 파일: 1행 포함
            merged_df = df
        else:
            # 두 번째 파일부터: 1행 제외
            merged_df = pd.concat(
                [merged_df, df.iloc[1:]],
                axis=0,
                ignore_index=True
            )

    merged_df.columns = merged_df.iloc[0]
    merged_df = merged_df[1:]
    merged_df.reset_index(drop=True, inplace=True)
    merged_df.to_excel(output_file, index=False)
    print(f"병합 완료! 파일 저장: {output_file}")

def extract_number(filename):
    match = re.search(r'\d+', filename)
    return int(match.group()) if match else float('inf')

folder_path = "C:/Users/1/Desktop/엑셀파일정리본/데이터추출나이포함"
output_file = "C:/Users/1/Desktop/엑셀파일정리본/데이터추출종합.xlsx"

merge_excel_files_vertically(folder_path, output_file)
