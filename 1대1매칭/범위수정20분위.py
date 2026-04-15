# -*- coding: utf-8 -*-
"""
Created on Wed Jan  7 13:59:56 2026

@author: 1
"""

import pandas as pd

# 엑셀 불러오기
file1 = pd.read_excel("C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭/case정보추출.xlsx")
file2 = pd.read_excel("C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭/control정보추출.xlsx")

Age_bins = [0, 19, 39, 59, 79, 99]
LOS_bins = [0, 17, 20, 22, 24, 26, 28, 35, 44, 47, 56, 70, 76, 90, 99, 125, 159, 190.5, 257, 398, 1937]



# 2️⃣ 파일1 범위 라벨링
file1['Age_range'] = pd.cut(file1['Age Group'], bins=Age_bins, labels=["1-19","20-39","40-59","60-79","80-99"])
file1['LOS_range'] = pd.cut(file1['LOS'], bins=LOS_bins, labels=["1-17","18-20","21-22","23-24","25-26","27-28","29-35","36-44","45-47","48-56","57-70","71-76","77-90","91-99","100-125","126-159","160-190","191-257","258-398","399-1937"])

# 3️⃣ 파일2 범위 라벨링 (같은 구간 기준)
file2['Age_range'] = pd.cut(file2['Age Group'], bins=Age_bins, labels=["1-19","20-39","40-59","60-79","80-99"])
file2['LOS_range'] = pd.cut(file2['LOS'], bins=LOS_bins, labels=["1-17","18-20","21-22","23-24","25-26","27-28","29-35","36-44","45-47","48-56","57-70","71-76","77-90","91-99","100-125","126-159","160-190","191-257","258-398","399-1937"])

# 3️⃣ 그룹 키 설정
group_cols = ['Age_range','Sex','LOS_range']

# 4️⃣ 그룹별 1:1 매칭 (작은 쪽 기준)
matched_rows = []

for key, f1_group in file1.groupby(group_cols):
    f2_group = file2.groupby(group_cols).get_group(key) if key in file2.groupby(group_cols).groups else pd.DataFrame()
    if f2_group.empty:
        continue
    
    # 1:1 매칭 길이 = 작은 쪽
    min_len = min(len(f1_group), len(f2_group))
    
    # 첫 n행만 선택
    f1_sel = f1_group.iloc[:min_len].reset_index(drop=True)
    f2_sel = f2_group.iloc[:min_len].reset_index(drop=True)
    
    # 결과 원하는 순서대로 만들기
    merged = pd.DataFrame({
        'Case': f1_sel['Case'],
        'Control': f2_sel['Control'],
        'Age_range': f1_sel['Age_range'],
        'Sex': f1_sel['Sex'],
        'LOS_range': f1_sel['LOS_range']
    })
    
    matched_rows.append(merged)

# 최종 결과
final_result = pd.concat(matched_rows, ignore_index=True)
print(final_result)
    
# 엑셀 파일로 저장
final_result.to_excel("C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭/matched_result_5%.xlsx", index=False)

print("✅ matched_result.xlsx 파일로 저장 완료") 

    
