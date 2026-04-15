# -*- coding: utf-8 -*-
"""
Created on Wed Feb 11 11:36:16 2026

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

# --- [함수 3] Lead 1 크롭 전용 함수 ---
def extract_lead1(img, x, y, w, h, padding=30):
    """
    img: 전처리가 완료된 이미지 (final_res)
    x, y: Lead 1 영역의 좌측 상단 시작 좌표
    w, h: 가로 너비, 세로 높이
    padding: 테두리 여백
    """
    img_h, img_w = img.shape[:2]
    
    # 여백을 포함한 좌표 계산 (이미지 경계를 벗어나지 않도록 조절)
    start_y = max(0, y - padding)
    end_y = min(img_h, y + h + padding)
    start_x = max(0, x - padding)
    end_x = min(img_w, x + w + padding)
    
    return img[start_y:end_y, start_x:end_x]

# --- 설정 및 경로 ---
input_dir = 'C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/ECG/valid_50_5'   # 실제 폴더명으로 변경
output_dir = 'C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/ECG/valid_50_6'  # 실제 폴더명으로 변경
os.makedirs(output_dir, exist_ok=True)

# [중요] 그림판에서 확인한 Lead 1의 실제 위치를 입력하세요
L1_X, L1_Y = 83, 395    # 예시 좌표
L1_W, L1_H = 493, 190    # 예시 크기
L1_PADDING = 10          # 여백

file_list = glob(os.path.join(input_dir, "*.[jJ][pP][gG]")) + \
            glob(os.path.join(input_dir, "*.[pP][nN][gG]"))

print(f"🚀 총 {len(file_list)}개의 파일에서 Lead 1 추출을 시작합니다.")

for i, file_path in enumerate(file_list):
    filename = os.path.basename(file_path)
    img = imread_korean(file_path)
    if img is None: continue

    # --- [여기에 본인의 1, 2, 3, 4번 전처리 로직이 들어갑니다] ---
    # ... (생략: 핑크 격자 제거 및 final_res 생성 코드) ...
    # final_res = ... (전처리가 완료된 결과물)
    
    # 5. Lead 1 영역만 크롭 실행
    lead1_cropped = extract_lead1(img, L1_X, L1_Y, L1_W, L1_H, L1_PADDING)

    # 6. 결과 저장
    if lead1_cropped.size > 0:
        save_name = f"L1_{filename}"
        save_path = os.path.join(output_dir, save_name)
        imwrite_korean(save_path, lead1_cropped)
    
    if (i + 1) % 10 == 0:
        print(f"[{i + 1}/{len(file_list)}] 크롭 완료...")

print("\n✨ 모든 작업이 끝났습니다! 결과 폴더를 확인해 보세요.")