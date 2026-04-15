# -*- coding: utf-8 -*-
"""
Created on Mon Jan  5 15:27:02 2026

@author: 1
"""

import pandas as pd
import os
import shutil




# 엑셀 불러오기
df1 = pd.read_excel("C:/Users/1/Desktop/1대1매칭/case정보추출.xlsx")
df2 = pd.read_excel("C:/Users/1/Desktop/1대1매칭/control정보추출.xlsx")

result_rows = []

# 1️⃣ 파일1의 A,B,C 값 기준 그룹화
grouped_df1 = df1.iloc[1:].groupby(df1.columns[1:].tolist(), sort=False)

for key, group in grouped_df1:
    # key = (A,B,C 값)
    # group = 파일1에서 해당 값이 있는 모든 행

    # 2️⃣ 파일2에서 일치 행 찾기
    matches = df2[df2.iloc[:, 1:].apply(lambda x: tuple(x) == key, axis=1)]

    # 파일1 중복 행 수, 파일2 일치 행 수
    n1 = len(group)
    n2 = len(matches)

    # 붙일 수 있는 최소 개수만 처리
    for idx in range(min(n1, n2)):
        # row1 = group.iloc[idx]
        row2 = matches.iloc[idx]
        # combined = [row1.iloc[0]] + row2.tolist()  # 파일1 첫 열 + 파일2 전체 행
        result_rows.append(row2)

# # 컬럼 이름 지정
# columns = [df1.columns[0]] + list(df2.columns)


source_folder = "C:/Users/1/Desktop/엑셀파일정리본/control군(데이터추출)"
# 4. 새로 생성할 폴더
new_folder = "C:/Users/1/Desktop/1대1매칭/Matched_control"
os.makedirs(new_folder, exist_ok=True)



# 결과 DataFrame 생성 후 저장
if result_rows:
    
    # 2. 첫 열 숫자 추출
    ids = [row[0] for row in result_rows]
    
    # 5. 폴더 내 파일 탐색
    for file in os.listdir(source_folder):
        # 파일 끝 숫자 추출
        name, ext = os.path.splitext(file)
        # 파일 이름 끝 숫자 찾기
        end_number = ''.join(filter(str.isdigit, name.split('_')[-1]))  # _101 이런 형식 가정
        if end_number:
            end_number = int(end_number)
            if end_number in ids:
                # 일치하는 ID 기준 폴더 생성
                # target_folder = os.path.join(new_folder, f"{end_number}")
                # os.makedirs(target_folder, exist_ok=True)
                # 파일 복사
                shutil.copy2(os.path.join(source_folder, file), new_folder)
                print(f"{file} → {new_folder}")
    # -----------------------------
    # 엑셀 파일 반복
    # -----------------------------
    # for file in files:
    #     if not file.endswith(".xlsx"):
    #         continue
        
    #     file_path = os.path.join(input_dir, file)
        
    #     # 파일 번호 추출 (파일 이름 숫자->환자번호)
    #     patient_number = numeric_sort(file)

        
else:
    print("붙일 행이 없습니다.")