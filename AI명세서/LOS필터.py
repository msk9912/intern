# -*- coding: utf-8 -*-
"""
Created on Tue Jan 20 13:26:19 2026

@author: 1
"""

import pandas as pd
import os


admKeywords = ["adm", "입실", "입원", "입원함", "EICU", "MICU", "NSICU", "SICU"]
disKeywords = ["사망", "퇴원", "퇴실", "dis", "discharge", "expired", "expire", "전동", "w/o", "w.o", "transfer", "asystole"]


results = []

target_row = 3  # 찾고 싶은 행 번호 (0이 첫 번째 줄)

adm = 0
dis = 0


# 내가 검사하고 싶은 폴더
folder_path = "C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년병합"


num = 0

for file in os.listdir(folder_path):

    if file.endswith(".xlsx"):
        # 1. 확장자 제거 (예: "123.xlsx" -> "123")
        name_without_ext = os.path.splitext(file)[0]
    file_path = os.path.join(folder_path, file)
    
    user_text2 = "C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년병합2/"
    
    output_file =f"{user_text2}{name_without_ext}.xlsx"
    
    try:
        # header=None으로 읽어야 모든 행을 인덱스로 접근하기 편합니다.
        df = pd.read_excel(file_path, header=None)
        
        if len(df) <= target_row:
            continue
            
        row_data = df.iloc[target_row]
        num_cols = len(row_data)


        # --- 로직 1: keywords_first (왼쪽부터 탐색) ---
        found_first = False
        for col_idx in range(num_cols):
            val_str = str(row_data[col_idx]).lower()
            for kw in admKeywords:
                if kw.lower() in val_str:
                    results.append({
                        '파일명': file, '검색기준': '처음위치',
                        '키워드': kw, '열번호': col_idx + 1, '내용': val_str
                    })
                    adm = col_idx
                    found_first = True; break
            if found_first: break

        # --- 로직 2: keywords_last (오른쪽부터 탐색) ---
        found_last = False
        for col_idx in range(num_cols - 1, -1, -1):
            val_str = str(row_data[col_idx]).lower()
            for kw in disKeywords:
                if kw.lower() in val_str:
                    results.append({
                        '파일명': file, '검색기준': '마지막위치',
                        '키워드': kw, '열번호': col_idx + 1, '내용': val_str
                    })
                    dis = col_idx
                    found_last = True; break
            if found_last: break
        header = df.iloc[:, :3]      # 1~2열     
        
        body = df.iloc[:, adm:dis+1]        # 3행부터
        
        final_df = pd.concat([header, body], axis=1)
        final_df.to_excel(output_file, index=False, header=False)
        print(f"병합 완료! 파일 저장: {output_file}")
    except Exception as e:
        print(f"오류 발생 ({file}): {e}")

# 3. 결과 출력
if results:
    result_df = pd.DataFrame(results)
    print(result_df.head(30))
    # 결과를 엑셀 파일로 따로 저장하고 싶다면 아래 주석 해제
    # result_df.to_excel("검색결과.xlsx", index=False)
else:
    print("해당 키워드를 찾지 못했습니다.")




