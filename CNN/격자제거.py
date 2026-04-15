# -*- coding: utf-8 -*-
"""
Created on Tue Feb 10 17:33:37 2026

@author: rladb
"""

import cv2
import numpy as np
import os
from glob import glob

# [함수] 한글 경로 읽기/쓰기 (생략)
def imread_korean(path):
    with open(path, "rb") as f:
        img_array = np.frombuffer(f.read(), dtype=np.uint8)
        img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
    return img

def imwrite_korean(path, img):
    try:
        ext = os.path.splitext(path)[1]
        result, encoded_img = cv2.imencode(ext, img)
        if result:
            with open(path, mode='w+b') as f:
                encoded_img.tofile(f)
            return True
    except: return False

input_dir = 'C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/ECG/valid_50_1'
output_dir = 'C:/Users/rladb/OneDrive/바탕 화면/인턴_김명서/ECG/valid_50_5'
os.makedirs(output_dir, exist_ok=True)

file_list = glob(os.path.join(input_dir, "*.[jJ][pP][gG]")) + glob(os.path.join(input_dir, "*.[pP][nN][gG]"))
print(f"총 {len(file_list)}개 회색 제거 작업 시작...")

for i, file_path in enumerate(file_list):
    filename = os.path.basename(file_path)
    img = imread_korean(file_path)
    if img is None: continue

    # 1. 핑크 격자 제거 (이전 로직)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    lower_pink = np.array([130, 30, 30])
    upper_pink = np.array([175, 255, 255])
    grid_mask = cv2.inRange(hsv, lower_pink, upper_pink)

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # 2. 회색 잔상 제거 핵심 (강력한 이진화)
    # 160보다 밝은 모든 회색을 흰색(255)으로 날려버립니다.
    # 이 수치를 140~180 사이에서 조절해 보세요. 낮을수록 선이 얇아지고 깨끗해집니다.
    _, clean_binary = cv2.threshold(gray, 160, 255, cv2.THRESH_BINARY)
    
    # 3. 그래프 보호하며 격자 제거 (수정된 부분)
    # 검은색 선이라고 판단되는 부분(예: 밝기 100 이하)을 추출
    graph_area = (gray < 100) 
    
    # 핑크 격자 마스크 중, '그래프 영역이 아닌 곳'만 골라서 흰색으로 덮기
    # 즉, 핑크색이면서 동시에 검은색인 곳은 건드리지 않습니다.
    target_mask = (grid_mask > 0) & (~graph_area)
    clean_binary[target_mask] = 255

    # 4. 검정 줄 강화 (선 연결성 확보)
    # 이미지가 많이 끊긴다면 iterations를 1로 유지하고, 
    # 선이 너무 얇으면 kernel 크기를 (2,2)에서 (3,3)으로 키워보세요.
    kernel = np.ones((2, 2), np.uint8)
    final_res = cv2.erode(clean_binary, kernel, iterations=1)

    # 저장 (이제 흰색 배경에 아주 진한 검정색만 남습니다)
    save_path = os.path.join(output_dir, f"pure_black_{filename}")
    imwrite_korean(save_path, final_res)
    
    if (i + 1) % 10 == 0:
        print(f"[{i + 1}/{len(file_list)}] 처리 중...")

print("✅ 회색 없는 깔끔한 검정 선 추출 완료!")