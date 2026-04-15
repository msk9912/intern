# -*- coding: utf-8 -*-
"""
Created on Tue Jan 20 17:04:30 2026

@author: 1
"""

import pandas as pd
import os
from natsort import natsorted
from datetime import datetime


# --- [추가] 참조 파일을 사전으로 변환하는 함수 ---
def create_ref_dict(ref_path):
    try:
        # 0열을 Key(파일명), 1열을 Value(정보)로 저장
        ref_df = pd.read_excel(ref_path, header=None)
        return {
            str(row[0]).replace('.0', '').strip(): row[1] 
            for _, row in ref_df.iterrows()
        }
    except Exception as e:
        print(f"⚠️ 참조 파일 로드 실패 ({ref_path}): {e}")
        return {}
    
def get_times_optimized(folder_path, ref_dict, folder_id, extension='.xlsx'):
    # 1. 파일 목록 가져오기 전 경로 존재 여부 확인
    if not os.path.exists(folder_path):
        print(f"❌ 경로를 찾을 수 없습니다: {folder_path}")
        return pd.DataFrame()

    files = [f for f in os.listdir(folder_path) if f.lower().endswith(extension.lower())]
    files = natsorted(files)
    
    total_count = len(files)
    print(f"\n📂 폴더: {folder_path}")
    print(f"✅ 발견된 파일: {total_count}개")

    results = []
    
    # 병렬 처리 대신, 엔진 최적화와 리스트 append만으로도 충분히 빠릅니다.
    for i, file in enumerate(files, 1):
        full_path = os.path.join(folder_path, file)
        filename_no_ext = os.path.splitext(file)[0] # 확장자 제외 파일명
        try:
            # calamine 엔진이 설치되어 있지 않다면 기본 엔진을 사용하도록 예외처리
            try:
                df = pd.read_excel(full_path, header=None, engine='calamine')
            except:
                df = pd.read_excel(full_path, header=None)

            if df.empty:
                print(f"⚠️ 파일이 비어있음: {file}")
                continue

            # 날짜/시간 추출
            def to_str(val): return str(val).strip().split(' ')[0]
            
            s_date, s_time = to_str(df.iloc[0, 3]), str(df.iloc[2, 3]).strip()
            e_date, e_time = to_str(df.iloc[0, -1]), str(df.iloc[2, -1]).strip()
            
            fmt = "%Y-%m-%d %H:%M"
            start_dt = datetime.strptime(f"{s_date} {s_time}", fmt)
            end_dt = datetime.strptime(f"{e_date} {e_time}", fmt)
            time_diff = int((end_dt - start_dt).total_seconds() / 3600)

            # 3. 💡 [핵심 추가] 참조 사전에서 1열 정보 가져오기
            # 파일명이 숫자로 되어 있을 수 있으므로 문자열로 변환하여 비교
            match_info = ref_dict.get(filename_no_ext, "정보없음")
            
            # 🔥 [핵심 수정] 0열_번호 앞에 '폴더ID_'를 붙여서 저장
            # 예: 1_1, 2_1 등
            results.append({
                '폴더': folder_id,             # 예: 1
                '파일명': filename_no_ext,      # 예: 1
                '참조_정보': match_info,       # 예: 118076199
                '경과시간(h)': time_diff       # 예: 95
            })
            results.append({'파일명': os.path.splitext(file)[0], '경과시간(h)': time_diff})
            
            if i % 10 == 0 or i == total_count:
                print(f"   >>> 진행 중: {i}/{total_count}")

        except Exception as e:
            print(f"❌ 파일 처리 중 진짜 에러 발생 ({file}): {e}")
            
    return pd.DataFrame(results)

# 실행부
if __name__ == "__main__":
    # --- 1. 참조 파일(엑셀파일1) 미리 읽기 ---
    # 1. 폴더별 참조 파일 경로 설정
    ref1 = r"C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/2023-2024 ICU 명단(필터링).xlsx"
    ref2 = r"C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/ICU명단(2025.05까지)필터링.xls"

    # 실행 시 폴더 번호(1, 2)를 세 번째 인자로 넣어줍니다.
    dict1, dict2 = create_ref_dict(ref1), create_ref_dict(ref2)
    
    # 경로 앞에 r을 붙여서 특수문자 오인식을 방지하세요.
    f1 = r"C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/23_24년병합"
    f2 = r"C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/25년병합2"

    # 괄호 안에 f1 뒤에 , ref_dict1이 들어가야 합니다.
    df1 = get_times_optimized(f1, dict1, folder_id=1) 
    df2 = get_times_optimized(f2, dict2, folder_id=2)

    # 2. 마지막 저장 부분 (열 순서 강제 지정)
    if not (df1.empty and df2.empty):
        # 1. 두 폴더 데이터 합치기
        final_df = pd.concat([df1, df2], ignore_index=True)

        # 2. 🔥 [해결책] 중요한 정보(참조_정보 등)가 비어있는 행은 삭제
        # 아래 행에 95만 덜렁 남는 현상을 방지합니다.
        final_df = final_df.dropna(subset=['참조_정보'])

        # 3. 열 순서 강제 지정 (4칸)
        final_df = final_df[['폴더', '파일명', '참조_정보', '경과시간(h)']]

        # 4. 숫자 포맷 정리
        for col in ['폴더', '파일명', '경과시간(h)']:
            final_df[col] = pd.to_numeric(final_df[col], errors='coerce')

        # 5. 정렬 (폴더별 -> 파일명순)
        final_df = final_df.sort_values(by=['폴더', '파일명'])

        # 6. 최종 저장 (index=False 필수)
        final_df.to_excel("최종_정리_완료.xlsx", index=False)
        
        print("\n✅ 모든 불필요한 행이 제거되었습니다. 엑셀을 확인하세요!")