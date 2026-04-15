# -*- coding: utf-8 -*-
"""
Created on Fri Jan 23 16:56:07 2026

@author: 1
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# --- [설정 구간] ---
input_file = 'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/중환자실23_24년종합.xlsx'          # 분석할 엑셀 파일명
target_col = 'Event'              # 키워드를 찾을 열 이름 (B열 등)
id_col = 'Enrollment'
search_words = ['EICU', 'MICU', 'NSICU', 'SICU'] # 찾고 싶은 키워드 리스트
output_file = 'C:/Users/1/Desktop/AI 명세서/AI 명세서/23_25년 데이터/검증 데이터/중환자실23_24년.xlsx' # 저장될 파일명

def process_and_replace_keyword():
    try:
        # 1. 데이터 불러오기
        df = pd.read_excel(input_file)
        
        # 2. 키워드 추출 및 치환 함수
        def replace_with_keyword(text):
            if pd.isna(text): return None
            text_str = str(text).lower() # 대소문자 무시용
            for word in search_words:
                if word.lower() in text_str:
                    # 원본 텍스트 대신 '정해진 키워드' 반환
                    return word 
            return None

        # 3. 3열(Event)의 값을 키워드로 직접 변경
        # 키워드가 없는 행은 None이 됩니다.
        df[target_col] = df[target_col].apply(replace_with_keyword)

        # 4. 키워드가 발견된 행만 남기기 (None 제거)
        final_df = df[df[target_col].notna()].copy()

        # 5. 중복 제거 (1열 ID와 변경된 3열 키워드가 같으면 중복 제거)
        before_count = len(final_df)
        final_df = final_df.drop_duplicates(subset=[id_col, target_col], keep='first')
        after_count = len(final_df)

        # 6. 결과 저장
        # final_df.to_excel(output_file, index=False)

        # 7. 결과 보고
        print(f"✅ 작업 완료: '{output_file}'")
        print(f"📝 3열('{target_col}')의 데이터가 정해진 키워드로 치환되었습니다.")
        print(f"🧹 중복 제거: {before_count}개 -> {after_count}개")
        
        print("\n" + "="*30)
        print("최종 키워드별 빈도수")
        print("-" * 30)
        print(final_df[target_col].value_counts())
        print("="*30)
        

        # 7. 기술통계 보고서 생성
        print("\n" + "📊 [기술통계 리포트]".center(40, "="))
        
        # (1) 데이터 요약 (행/열 개수)
        print(f"• 전체 데이터 건수: {len(final_df)}건")
        print(f"• 유니크한 ID 개수: {final_df[id_col].nunique()}개")
        
        # (2) 키워드별 상세 빈도 및 비율
        counts = final_df[target_col].value_counts()
        percent = final_df[target_col].value_counts(normalize=True) * 100
        stats_df = pd.DataFrame({'빈도수': counts, '비율(%)': percent.round(2)})
        
        print("\n[키워드별 분포]")
        print(stats_df)

        # (3) 수치형 데이터가 있다면 요약 통계 출력
        # 예: 만약 'Amount'나 'Score' 같은 열이 있다면 자동으로 계산
        numeric_cols = final_df.select_dtypes(include=['number']).columns
        if not numeric_cols.empty:
            print("\n[수치 데이터 요약]")
            print(final_df[numeric_cols].describe().T[['mean', 'std', 'min', '50%', 'max']])

        # (4) 그룹별 통계 (예: 키워드별 특정 수치 평균)
        # print("\n[키워드별 평균 수치]")
        # print(final_df.groupby(target_col)[numeric_cols].mean())

        print("="*45)
        
        plot_statistics(final_df, target_col)

    except Exception as e:
        print(f"⚠️ 오류 발생: {e}")
        
# 한글 깨짐 방지 설정 (Windows 기준)
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

def plot_statistics(df, target_col):
    plt.figure(figsize=(4, 6))
    
    # 1. 키워드 빈도수 히스토그램 (Count Plot)
    sns.countplot(data=df, x=target_col, order=df[target_col].value_counts().index, palette='viridis')
    
    plt.title('2025 중환자실 분포', fontsize=15)
    plt.xlabel('중환자실', fontsize=12)
    plt.ylabel('빈도수', fontsize=12)
    plt.xticks(rotation=45) # 글자가 겹치지 않게 회전
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    process_and_replace_keyword()
    