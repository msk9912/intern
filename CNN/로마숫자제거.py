# -*- coding: utf-8 -*-
"""
Created on Wed Feb 11 18:01:25 2026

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
    except:
        return None

# --- [함수 2] 한글 경로 저장 ---
def imwrite_korean(path, img):
    try:
        ext = os.path.splitext(path)[1]
        _, encoded_img = cv2.imencode(ext, img)
        with open(path, mode='w+b') as f:
            encoded_img.tofile(f)
        return True
    except:
        return False

# --- [함수 3] 영역 추출 및 로마 숫자 제거 ---
def extract_lead1_and_remove_label(img, x, y, w, h, pad_size=40, erase_size=45):
    img_h, img_w = img.shape[:2]
    x1, y1 = max(0, x), max(0, y)
    x2, y2 = min(img_w, x + w), min(img_h, y + h)
    
    # 1. 원본에서 영역 크롭 (데이터 보존을 위해 copy 사용)
    cropped = img[y1:y2, x1:x2].copy()
    c_h, c_w = cropped.shape[:2]

    # 2. 로마 숫자(I) 제거 로직 (왼쪽 하단을 흰색으로 덮음)
    # cropped[세로범위, 가로범위] = [B, G, R] (컬러 이미지 기준)
    if len(cropped.shape) == 3:
        cropped[c_h - erase_size : c_h, 0 : erase_size] = [255, 255, 255]
    else:
        cropped[c_h - erase_size : c_h, 0 : erase_size] = 255

    # 3. 흰색 배경 생성 (패딩 포함)
    channels = img.shape[2] if len(img.shape) == 3 else 1
    if channels == 3:
        white_bg = np.full((c_h + pad_size*2, c_w + pad_size*2, 3), 255, dtype=np.uint8)
    else:
        white_bg = np.full((c_h + pad_size*2, c_w + pad_size*2), 255, dtype=np.uint8)

    # 4. 중앙에 크롭된 이미지 배치
    white_bg[pad_size:pad_size+c_h, pad_size:pad_size+c_w] = cropped
    return white_bg

# --- 설정 ---
input_dir = 'C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/ECG/valid_50_5'   # 원본 이미지 폴더 경로
output_dir = 'C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/ECG/valid_50_8' # 결과 저장 폴더 경로
os.makedirs(output_dir, exist_ok=True)

# 본인의 이미지에 맞는 Lead 1 영역 좌표
L1_X, L1_Y, L1_W, L1_H = 83, 394, 493, 190 
WHITE_PAD = 30  # 흰색 테두리 두께
ERASE_SIZE = 30 # 왼쪽 하단 로마 숫자를 지울 크기 (픽셀 단위)

# 이미지 파일 목록 가져오기
file_list = glob(os.path.join(input_dir, "*.[jJ][pP][gG]")) + \
            glob(os.path.join(input_dir, "*.[pP][nN][gG]"))

for file_path in file_list:
    filename = os.path.basename(file_path)
    img = imread_korean(file_path)
    
    if img is None:
        print(f"❌ 읽기 실패: {filename}")
        continue

    # 전처리 및 로마 숫자 제거 실행
    final_output = extract_lead1_and_remove_label(img, L1_X, L1_Y, L1_W, L1_H, WHITE_PAD, ERASE_SIZE)

    # 저장
    save_path = os.path.join(output_dir, f"clean_{filename}")
    if imwrite_korean(save_path, final_output):
        print(f"✅ 처리 완료: clean_{filename}")
    else:
        print(f"❌ 저장 실패: {filename}")

print("\n🎉 모든 이미지 처리가 완료되었습니다!")