# -*- coding: utf-8 -*-
"""
Created on Wed Feb 11 17:45:46 2026

@author: rladb
"""

import cv2
import numpy as np
import os
from glob import glob

# --- [함수 1] 한글 경로 읽기 ---
def imread_korean(path):
    try:
        with open(path, "rb") as f:
            img_array = np.frombuffer(f.read(), dtype=np.uint8)
            img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
        return img
    except: return None

# --- [함수 2] 한글 경로 저장 ---
def imwrite_korean(path, img):
    try:
        ext = os.path.splitext(path)[1]
        _, encoded_img = cv2.imencode(ext, img)
        with open(path, mode='w+b') as f:
            encoded_img.tofile(f)
        return True
    except: return False

def extract_lead1_with_white_bg(img, x, y, w, h, pad_size=40):
    img_h, img_w = img.shape[:2]
    x1, y1 = max(0, x), max(0, y)
    x2, y2 = min(img_w, x + w), min(img_h, y + h)
    
    cropped = img[y1:y2, x1:x2]
    c_h, c_w = cropped.shape[:2]
    
    # --- 수정된 부분: (높이, 너비, 3) 형태로 생성 ---
    # img.shape[2]를 사용하여 원본 이미지와 동일한 채널 수를 갖게 합니다.
    channels = img.shape[2] if len(img.shape) == 3 else 1
    
    if channels == 3:
        white_bg = np.full((c_h + pad_size*2, c_w + pad_size*2, 3), 255, dtype=np.uint8)
    else:
        white_bg = np.full((c_h + pad_size*2, c_w + pad_size*2), 255, dtype=np.uint8)
    # -------------------------------------------

    # 중앙에 복사
    white_bg[pad_size:pad_size+c_h, pad_size:pad_size+c_w] = cropped
    return white_bg

# --- 설정 ---
input_dir = 'C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/ECG/valid_50_5'   # 실제 폴더명으로 변경
output_dir = 'C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/ECG/valid_50_7'  # 실제 폴더명으로 변경
os.makedirs(output_dir, exist_ok=True)

# 본인의 이미지에 맞는 Lead 1 영역 좌표
L1_X, L1_Y, L1_W, L1_H = 83, 395, 493, 190 
WHITE_PAD = 30  # 흰색 테두리 두께

file_list = glob(os.path.join(input_dir, "*.[jJ][pP][gG]")) + glob(os.path.join(input_dir, "*.[pP][nN][gG]"))

for i, file_path in enumerate(file_list):
    filename = os.path.basename(file_path)
    img = imread_korean(file_path)
    if img is None: continue

    # [1~4번 전처리 로직 실행 후 final_res가 나왔다고 가정]
    # ... (생략된 전처리 코드) ...
    # final_res = ... 

    # 5. 흰색 배경을 두른 채로 크롭
    final_output = extract_lead1_with_white_bg(img, L1_X, L1_Y, L1_W, L1_H, WHITE_PAD)

    # 6. 저장
    imwrite_korean(os.path.join(output_dir, f"clean_{filename}"), final_output)

print("✅ 모든 이미지에 흰색 배경 여백 처리가 완료되었습니다!")