# 🫀 생체신호 기반 심정지 예측 AI

> 의료기기 AI개발팀 인턴 프로젝트 · 2025.12 ~ 2026.02

심박수(HR)와 호흡수(RR) 데이터를 시계열 형태로 전처리하고, LSTM 기반 이진 분류 모델로 심정지 발생 가능성을 예측한 프로젝트입니다.

모델 개발과 함께 대량 Excel 파일 전처리 자동화, 환자 특성 통계 분석, AI 명세서 및 GMP 관련 문서 작성 지원 업무를 수행했습니다.

---

## 📌 주요 업무

- 환자별 생체신호 데이터를 날짜·시간순으로 정제
- 불규칙한 측정 데이터를 1분 간격으로 재구성
- 시간 기반 보간으로 HR·RR 결측값 처리
- 60개 시점 × 2개 피처의 LSTM 입력 Sequence 생성
- LSTM 기반 심정지 예측 모델 설계·학습·평가
- 수백 개 Excel 파일 처리에 멀티프로세싱 적용
- 성별·연령·BMI·재원일수(LOS) 통계 분석
- 생존곡선 및 통계 검정 결과 시각화

---

## 🛠 기술 스택

`Python` · `Pandas` · `NumPy` · `TensorFlow/Keras` · `Scikit-learn` · `Matplotlib` · `OpenPyXL` · `Multiprocessing`

---

## 🔄 데이터 처리 흐름

```text
Excel 원본 데이터
  ↓
날짜·시간 결합 및 정렬
  ↓
1분 단위 Reindex
  ↓
HR·RR 시간 기반 보간
  ↓
60 × 2 Sequence 생성
  ↓
LSTM 모델 학습
  ↓
성능 평가 및 시각화
```

---

## 🧠 모델 구성

- 입력 형태: `(batch, 60, 2)`
- LSTM: `128 → 64 → 32`
- Dropout: `0.2`
- 출력층: Sigmoid 기반 이진 분류
- Optimizer: Adam
- Loss: Binary Cross Entropy
- EarlyStopping으로 과적합 방지

---

## 📊 평가 지표

정확도만으로 판단하지 않고 다음 지표를 함께 확인했습니다.

- Confusion Matrix
- Precision
- Recall
- F1-score
- ROC Curve
- AUROC

---

## ⚡ 전처리 효율 개선

여러 환자별 Excel 파일을 순차 처리하는 대신 `multiprocessing.Pool`을 적용해 CPU 코어를 활용하도록 구성했습니다.

- 파일 단위 병렬 처리
- `cpu_count()` 기반 프로세스 수 설정
- `openpyxl`의 read-only 모드 활용
- 처리 결과를 DataFrame으로 병합해 Excel로 저장

---

## 📈 통계 분석

AI 명세서와 GMP 관련 문서 작성을 지원하기 위해 다음 분석 코드를 작성했습니다.

- 성별·연령·BMI 분포 분석
- 재원일수(LOS) 산출 및 비교
- 그룹 간 통계 검정
- Kaplan–Meier 생존곡선 시각화

---

## 📁 저장소 구성

| 폴더 | 내용 |
|---|---|
| `train_test` | LSTM 모델 학습 및 평가 |
| `1대1매칭` | 환자 데이터 매칭, 1분 단위 보간 및 전처리 |
| `AI명세서` | BMI·연령·성별·LOS 통계 분석 및 생존곡선 |
| `CNN` | 데이터 불균형 처리 및 모델 실험 |

---

## 🔒 데이터 안내

의료 데이터의 보안과 개인정보 보호를 위해 실제 환자 데이터와 상세 결과 수치는 저장소에 포함하지 않았습니다. 코드 실행 시 로컬 데이터 경로를 환경에 맞게 수정해야 합니다.