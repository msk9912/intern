# -*- coding: utf-8 -*-
"""
Created on Tue Jan 27 13:28:26 2026

@author: 1
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# 한글 깨짐 방지 설정
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

def process_and_replace_keyword():
    try:
        # 1. 데이터 불러오기
        df = pd.read_excel(input_file)
        
        # [추가] 1-1. 2열(B열)이 2023으로 시작하는 데이터만 필터링
        # 컬럼 인덱스로 접근하기 위해 df.columns[1]을 사용합니다.
        date_col = df.columns[1] 
        initial_count = len(df)
        
        # 데이터를 문자열로 변환 후 '2023'으로 시작하는지 확인
        df = df[df[date_col].astype(str).str.startswith('2024')].copy()
        filtered_count = len(df)
        
        print(f"📅 필터링 완료: 2023년 데이터 ({initial_count}건 -> {filtered_count}건)")

        # 2. 키워드 추출 및 치환 함수
        def replace_with_keyword(text):
            if pd.isna(text): return None
            text_str = str(text).lower()
            for word in search_words:
                if word.lower() in text_str:
                    return word 
            return None

        # 3. 타겟 열 치환 및 필터링
        df[target_col] = df[target_col].apply(replace_with_keyword)
        final_df = df[df[target_col].notna()].copy()

        # 4. 중복 제거
        before_count = len(final_df)
        final_df = final_df.drop_duplicates(subset=[id_col, target_col], keep='first')
        after_count = len(final_df)

        # 7. 기술통계 및 결과 출력
        print("\n" + "📊 [2023년 기술통계 리포트]".center(40, "="))
        print(f"• 최종 분석 대상 건수: {len(final_df)}건")
        
        counts = final_df[target_col].value_counts()
        percent = final_df[target_col].value_counts(normalize=True) * 100
        stats_df = pd.DataFrame({'빈도수': counts, '비율(%)': percent.round(2)})
        
        print("\n[2023년 키워드별 분포]")
        print(stats_df)
        print("="*45)

        # 히스토그램 시각화 호출
        plot_statistics(final_df, target_col)

    except Exception as e:
        print(f"⚠️ 오류 발생: {e}")

def plot_statistics(df, target_col):
    plt.figure(figsize=(4, 6)) # 가로 길이를 조금 늘려 가독성을 높였습니다.
    
    # 1. 색상 팔레트 변경: 'Paired' (구분이 명확하고 세련된 색상)
    # 다른 추천: 'Set3' (파스텔), 'deep' (차분함), 'Spectral' (화려함)
    ax = sns.countplot(
        data=df, 
        x=target_col, 
        order=df[target_col].value_counts().index, 
        palette='Paired',
        hue=target_col,    # 막대별 색상 지정
        legend=False       # 범례 숨기기
    )
    


    plt.title('2024 중환자실 분포', fontsize=16, pad=20)
    plt.xlabel('중환자실 구분', fontsize=12)
    plt.ylabel('환자 수 (빈도)', fontsize=12)
    plt.xticks(rotation=45)
    plt.grid(axis='y', linestyle='--', alpha=0.4)
    
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    # 변수 설정 (실제 환경에 맞게 수정하세요)
    input_file = "C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/중환자실23_24년종합.xlsx"
    target_col = "Event" # 3열 이름
    id_col = "Enrollment"        # 1열 이름
    search_words = ['EICU', 'MICU', 'NSICU', 'SICU']
    
    process_and_replace_keyword()