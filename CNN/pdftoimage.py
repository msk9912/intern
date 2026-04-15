# -*- coding: utf-8 -*-
"""
Created on Tue Feb 10 14:43:53 2026

@author: rladb
"""

import os
from pdf2image import convert_from_path

# 설정값 (본인의 경로로 수정하세요)
input_dir = 'C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/ECG/valid_50'        
output_root = 'C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/ECG/valid_50_1'   
poppler_path = None # Windows라면 r'C:\poppler-xx\bin' 경로 입력

if not os.path.exists(output_root):
    os.makedirs(output_root)

for filename in os.listdir(input_dir):
    if filename.lower().endswith(".pdf"):
        pdf_path = os.path.join(input_dir, filename)
        
        # 1. 확장자를 제외한 순수 파일명 추출 (예: 'test.pdf' -> 'test')
        file_base_name = os.path.splitext(filename)[0]
        
        # 2. 저장 경로 설정 (폴더를 따로 안 만든다고 하셨으니 output_root로 바로 설정)
        save_dir = output_root 

        print(f"변환 중: {filename}...")

        try:
            # PDF를 이미지로 변환
            pages = convert_from_path(pdf_path, dpi=200, poppler_path=poppler_path)

            for i, page in enumerate(pages):
                # 3. 파일명에 페이지 번호를 붙여서 중복 방지 (파일명_01.jpg 형식)
                image_name = f"{file_base_name}.jpg"
                full_save_path = os.path.join(save_dir, image_name)
                
                page.save(full_save_path, "JPEG")
                
        except Exception as e:
            print(f"오류 발생 ({filename}): {e}")

print("모든 변환이 완료되었습니다!")