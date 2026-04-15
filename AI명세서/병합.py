# -*- coding: utf-8 -*-
"""
Created on Fri Jan 16 14:31:36 2026

@author: 1
"""



import pandas as pd
import numpy as np
import os
import re


# -----------------------------
# 파일 선택 함수
# -----------------------------
def select_files_by_start(input_dir, start_string):
    """
    특정 폴더 내에서 파일명이 start_string으로 시작하는 파일 리스트 반환
    """
    selected_files = []
    for file in os.listdir(input_dir):
        if file.startswith(start_string) and file.endswith(".xlsx"):
            selected_files.append(os.path.join(input_dir, file))
    return selected_files


# -----------------------------
# 3열 비교 함수
# -----------------------------
def compare_third_column(file_list):
    if not file_list:
        return False  # 파일 리스트가 비어있으면 False

    col3_values = []
    for file in file_list:
        df = pd.read_excel(file, header=None, dtype=str)
        col3 = df.iloc[:, 2].dropna().tolist()
        col3_values.append(col3)

    first_col3 = col3_values[0]
    all_match = all(first_col3 == vals for vals in col3_values[1:])
    return all_match


# -----------------------------
# 숫자 추출용 함수 (하나만 사용)
# -----------------------------
def extract_number(filename):
    """
    파일 이름 끝에서 숫자 추출
    예: "Report_1.xlsx" → 1
    """
    basename = os.path.basename(filename)
    match = re.search(r'(\d+)(?=\.xlsx$)', basename)
    if match:
        return int(match.group(1))
    else:
        return float('inf')


# -----------------------------
# 병합 함수
# -----------------------------
def merge_files_by_column(file_list, output_file):
    """
    파일 제목 끝 숫자 기준 정렬 후 병합
    1번 파일은 그대로, 2번부터 4열부터 붙여넣기
    """

    # 숫자 기준 정렬
    files_sorted = sorted(file_list, key=extract_number)

    # print("선택된 파일:", files_sorted)

    merged_df = None
    for idx, file in enumerate(files_sorted):
        df = pd.read_excel(file, header=None, dtype=str)

        if idx == 0:
            merged_df = df.copy()  # 1번 파일 그대로
        else:
            cols_to_add = df.iloc[:, 3:]  # 4열부터
            merged_df = pd.concat([merged_df, cols_to_add], axis=1)

    # 최종 저장
    merged_df.iloc[0] = merged_df.iloc[0].ffill()
    merged_df.columns = merged_df.iloc[0]       # 새 헤더 지정
    merged_df = merged_df[1:]
    merged_df.reset_index(drop=True, inplace=True)

    merged_df.to_excel(output_file, index=False)
    print(f"병합 완료! 파일 저장: {output_file}")



def merge_columns_if_not_identical(list1, list2):
    if list1 == list2:
        return list1.copy()

    result = []
    set1 = set(list1)

    # list2에서 list1에 없는 값 임시 저장
    pending = []

    i2 = 0
    for item1 in list1:
        # list2를 item1이 나올 때까지 훑으면서
        while i2 < len(list2) and list2[i2] != item1:
            if list2[i2] not in set1 and list2[i2] not in pending:
                pending.append(list2[i2])
            i2 += 1

        # pending 값들을 item1 앞에 끼워 넣기
        result.extend(pending)
        pending.clear()

        # 공통 요소 추가
        result.append(item1)

        # item1을 list2에서 찾았으면 다음으로 이동
        if i2 < len(list2) and list2[i2] == item1:
            i2 += 1

    # list2 끝까지 남은 전용 값은 뒤에 추가
    while i2 < len(list2):
        if list2[i2] not in set1 and list2[i2] not in result:
            result.append(list2[i2])
        i2 += 1

    return result



def get_third_column(file_path):
    df = pd.read_excel(file_path)
    return df.iloc[:, 2].dropna().tolist()


def merge_with_reference(df, col_index, ref_list):
    result_rows = []

    original_col = df.iloc[:, col_index].tolist()

    for item in ref_list:
        if item in original_col:
            row_idx = original_col.index(item)
            row = df.iloc[row_idx, :].tolist()
        else:
            row = [np.nan] * df.shape[1]
            row[col_index] = item
        result_rows.append(row)

    return pd.DataFrame(result_rows, columns=df.columns)



def make_merged_third_column(selected_files, input_dir):
    """
    여러 엑셀 파일의 3열을 merge_columns_if_not_identical 기준으로 합쳐서 반환
    """
    merged_result = []

    files_sorted = sorted(selected_files, key=extract_number)

    for i, file_name in enumerate(files_sorted):
        file_path = os.path.join(input_dir, file_name)
        col_data = get_third_column(file_path)

        if i == 0:
            merged_result = col_data
        else:
            merged_result = merge_columns_if_not_identical(merged_result, col_data)

    return merged_result


def align_first_excel_with_header(file_path, merged_result):
    df = pd.read_excel(file_path, header=None, dtype=str)

    header = df.iloc[:2]      # 1~2행
    body = df.iloc[2:]        # 3행부터

    body_aligned = merge_with_reference(
        body,
        col_index=2,
        ref_list=merged_result
    )

    return pd.concat([header, body_aligned], ignore_index=True)



def align_and_extract_extra_with_header(file_path, merged_result):
    df = pd.read_excel(file_path, header=None, dtype=str)

    header = df.iloc[:2, 3:]   # 1~2행, 4열부터
    body = df.iloc[2:]         # 3행부터

    body_aligned = merge_with_reference(
        body,
        col_index=2,
        ref_list=merged_result
    )

    body_extra = body_aligned.iloc[:, 3:]  # 4열부터

    return pd.concat([header, body_extra], ignore_index=True)




input_dir = "C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년"           # 원본 엑셀 파일이 있는 폴더
num = 0




for i in range(138):
    num = f"{i+1}"


    
    user_text1 = "_"

    start_title = f"{num}{user_text1}"  
    
    user_text2 = "C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년병합/"
    
    output_file =f"{user_text2}{num}.xlsx"

    # -----------------------------
    # 파일 선택
    # -----------------------------
    selected_files = []
    
    # 1. 파일 선택
    selected_files = select_files_by_start(input_dir, start_title)
    # print("선택된 파일:", selected_files)
    
    if len(selected_files) == 0:
        continue

    # 숫자 기준 정렬
    files_sorted = sorted(selected_files, key=extract_number)

    # 2. 3열 비교
    if compare_third_column(selected_files):
        print("3열 값이 모두 일치 ✅")
        merge_files_by_column(selected_files, output_file)
    else:
        print("3열 값이 일치하지 않음 ❌")
        files_sorted = sorted(selected_files, key=extract_number)
        print("선택된 파일:", files_sorted)
    
        # 기준 3열 리스트
        merged_result = make_merged_third_column(files_sorted, input_dir)
        
        # 엑셀1 (기준 틀)
        first_path = os.path.join(input_dir, files_sorted[0])
        final_df = align_first_excel_with_header(first_path, merged_result)
        
        # 엑셀2~N
        for file_name in files_sorted[1:]:
            file_path = os.path.join(input_dir, file_name)
        
            df_extra = align_and_extract_extra_with_header(
                file_path,
                merged_result
            )
        
            final_df = pd.concat([final_df, df_extra], axis=1)
        
        # 저장
        # final_df = final_df.iloc[1:]              # 엑셀 1행 제거
        final_df.iloc[0] = final_df.iloc[0].ffill()
        final_df.columns = final_df.iloc[0]       # 새 헤더 지정
        final_df = final_df[1:]
        final_df.reset_index(drop=True, inplace=True)

        final_df.to_excel(output_file, index=False)
        print(f"병합 완료! 파일 저장: {output_file}")


