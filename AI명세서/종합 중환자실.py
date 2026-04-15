# -*- coding: utf-8 -*-
"""
Created on Tue Jan 27 13:41:28 2026

@author: 1
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# 한글 깨짐 방지 설정
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

def process_full_combined_data():
    try:
        # 1. 두 파일 불러오기 및 합치기
        print("📂 모든 파일 읽는 중...")
        file_list = [input_file1, input_file2]
        df_list = []
        
        for file in file_list:
            temp_df = pd.read_excel(file)
            df_list.append(temp_df)
        
        # 전체 데이터 통합
        df = pd.concat(df_list, ignore_index=True)
        print(f"✅ 전체 데이터 통합 완료: 총 {len(df)}건")

        # 2. 키워드 추출 및 치환 함수
        def replace_with_keyword(text):
            if pd.isna(text): return None
            text_str = str(text).lower()
            for word in search_words:
                if word.lower() in text_str:
                    return word 
            return None

        # 3. 타겟 열 치환 및 유효 데이터 추출 (필터링 없이 전체 대상)
        df[target_col] = df[target_col].apply(replace_with_keyword)
        final_df = df[df[target_col].notna()].copy()

        # 4. [수정됨] 중복 제거 과정 생략
        # 이미 정리된 데이터이므로 drop_duplicates 과정을 거치지 않습니다.
        final_count = len(final_df)

        # 5. 기술통계 리포트 출력
        print("\n" + "📊 [전체 통합 데이터 기술통계]".center(40, "="))
        print(f"• 전체 통합 수집 건수: {len(df)}건")
        print(f"• 최종 분석 대상 건수: {final_count}건")
        
        if final_count > 0:
            counts = final_df[target_col].value_counts()
            percent = final_df[target_col].value_counts(normalize=True) * 100
            stats_df = pd.DataFrame({'빈도수': counts, '비율(%)': percent.round(2)})
            
            print("\n[전체 키워드 분포 상세]")
            print(stats_df)
        print("="*45)

        # 6. 히스토그램 시각화
        plot_statistics(final_df, target_col)

    except Exception as e:
        print(f"⚠️ 오류 발생: {e}")

def plot_statistics(df, target_col):
    plt.figure(figsize=(4, 6))
    
    # 히스토그램 색상 테마 변경 (전체 데이터임을 강조하기 위해 파스텔톤 사용)
    ax = sns.countplot(
        data=df, 
        x=target_col, 
        order=df[target_col].value_counts().index, 
        palette='Set2' 
    )
    
    # 막대 상단에 숫자 표시
    # for p in ax.patches:
    #     ax.annotate(f'{int(p.get_height())}', (p.get_x() + p.get_width() / 2., p.get_height()),
    #                 ha='center', va='center', fontsize=11, fontweight='bold', xytext=(0, 8),
    #                 textcoords='offset points')

    plt.title('중환자실 분포', fontsize=16, pad=20)
    plt.xlabel('중환자실', fontsize=12)
    plt.ylabel('빈도수', fontsize=12)
    plt.xticks(rotation=45)
    plt.grid(axis='y', linestyle=':', alpha=0.5)
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    # 설정값 (환경에 맞춰 수정)
    input_file1 = "C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/중환자실23_24년종합.xlsx"
    input_file2 = "C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/중환자실25년종합.xlsx"
    target_col = "Event"
    id_col = "Enrollment"
    search_words = ['EICU', 'MICU', 'NSICU', 'SICU']
    
    process_full_combined_data()