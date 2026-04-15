# -*- coding: utf-8 -*-
"""
Created on Wed Jan 28 17:36:53 2026

@author: 1
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import confusion_matrix, roc_curve, auc, f1_score, precision_score, recall_score
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.callbacks import EarlyStopping
from tensorflow.keras.optimizers import Adam

# ==========================================
# 1. 데이터 준비 및 전처리 함수
# ==========================================
def load_and_preprocess(train_path, test_path, time_steps=60, features=2):
    # 데이터 로드
    train_df = pd.read_csv(train_path)
    test_df = pd.read_csv(test_path)
    
    # X, y 분리 (마지막 열이 라벨)
    X_train_raw = train_df.iloc[:, :-1].values
    y_train = train_df.iloc[:, -1].values
    X_test_raw = test_df.iloc[:, :-1].values
    y_test = test_df.iloc[:, -1].values
    
    # 스케일링 (학습 데이터 기준)
    scaler = MinMaxScaler()
    X_train_scaled = scaler.fit_transform(X_train_raw)
    X_test_scaled = scaler.transform(X_test_raw) # Test는 transform만!
    
    # LSTM 입력용 3D 변환 (N, 60, 2)
    # [F1_1, F2_1, F1_2, F2_2...] 구조일 때 단순 reshape 사용
    X_train_3D = X_train_scaled.reshape(X_train_scaled.shape[0], time_steps, features)
    X_test_3D = X_test_scaled.reshape(X_test_scaled.shape[0], time_steps, features)
    
    return X_train_3D, y_train, X_test_3D, y_test, scaler

# ==========================================
# 2. 메인 실행부
# ==========================================
if __name__ == "__main__":
    # 파일명 설정 (실제 경로에 맞게 수정하세요)
    TRAIN_FILE = 'C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭2/under_augment.csv'
    TEST_FILE = 'C:/Users/1/Desktop/2025 심정지 예측 모델/1대1매칭2/test.csv'
    
    # 데이터 준비
    X_train, y_train, X_test, y_test, scaler = load_and_preprocess(TRAIN_FILE, TEST_FILE)
    
    print(f"✅ 학습 데이터 형태: {X_train.shape}")
    print(f"✅ 테스트 데이터 형태: {X_test.shape}")

# 3. LSTM 모델 설계
    model = Sequential([
        # 첫 번째 LSTM 레이어 (다음이 LSTM이므로 True)
        LSTM(128, input_shape=(60, 2), return_sequences=True),
        Dropout(0.2),
        
        # 두 번째 LSTM 레이어 (다음이 또 LSTM이므로 True로 변경!)
        LSTM(64, return_sequences=True), 
        Dropout(0.2),
        
        # 세 번째 LSTM 레이어 (다음이 Dense이므로 False - 기본값)
        LSTM(32, return_sequences=False),
        Dropout(0.2), # 일관성을 위해 여기도 Dropout을 넣어주는 게 좋습니다.

        # 출력층
        Dense(1, activation='sigmoid') 
    ])
    model.compile(
        optimizer=Adam(learning_rate=0.0001),
        loss='binary_crossentropy',
        metrics=['accuracy']
    )

    # 4. EarlyStopping 설정
    early_stop = EarlyStopping(
        monitor='val_loss', 
        patience=10,             # 7번 참아보고 안 좋아지면 종료
        restore_best_weights=True, 
        verbose=1
    )

    # 5. 모델 학습
    print("\n🚀 학습을 시작합니다...")
    history = model.fit(
        X_train, y_train,
        epochs=100,             # EarlyStopping이 있으므로 넉넉히 설정
        batch_size=32,
        validation_data=(X_test, y_test),
        callbacks=[early_stop],
        verbose=1
    )

    # 6. 결과 평가 및 시각화
    print("\n📊 모델 평가 중...")
    loss, acc = model.evaluate(X_test, y_test)
    print(f"🎯 최종 테스트 정확도: {acc:.4f}")

    # 오차 추이 시각화
    
    plt.figure(figsize=(12, 5))
    plt.subplot(1, 2, 1)
    plt.plot(history.history['loss'], label='Train Loss')
    plt.plot(history.history['val_loss'], label='Val Loss')
    plt.title('Loss Trend')
    plt.legend()

    # 정확도 추이 시각화
    plt.subplot(1, 2, 2)
    plt.plot(history.history['accuracy'], label='Train Acc')
    plt.plot(history.history['val_accuracy'], label='Val Acc')
    plt.title('Accuracy Trend')
    plt.legend()
    plt.show()
    
    
    


    # 1. 예측값 생성
    # 모델이 내뱉는 값은 0~1 사이의 확률이므로 0.5를 기준으로 0과 1로 변환합니다.
    y_pred_prob = model.predict(X_test).ravel()
    y_pred = (y_pred_prob > 0.5).astype(int)
    
    # 2. Confusion Matrix 시각화
    cm = confusion_matrix(y_test, y_pred)
    plt.figure(figsize=(6, 5))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=['Predicted 0', 'Predicted 1'], yticklabels=['Actual 0', 'Actual 1'])
    plt.title('Confusion Matrix')
    plt.xlabel('Predicted')
    plt.ylabel('Actual')
    plt.show()
    
    # 3. 주요 지표 계산 및 출력
    precision = precision_score(y_test, y_pred)
    recall = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    
    print("\n✨ 모델 성능 분석 결과 ✨")
    print(f"✅ 정밀도 (Precision): {precision:.4f}")
    print(f"✅ 민감도 (Recall/Sensitivity): {recall:.4f}")
    print(f"✅ F1 Score: {f1:.4f}")
    
    # 4. AUROC 시각화
    fpr, tpr, thresholds = roc_curve(y_test, y_pred_prob)
    roc_auc = auc(fpr, tpr)
    
    
    
    plt.figure(figsize=(6, 5))
    plt.plot(fpr, tpr, color='darkorange', lw=2, label=f'ROC curve (area = {roc_auc:.4f})')
    plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--')
    plt.xlabel('False Positive Rate (1 - Specificity)')
    plt.ylabel('True Positive Rate (Sensitivity)')
    plt.title('Receiver Operating Characteristic (AUROC)')
    plt.legend(loc="lower right")
    plt.show()
    
    # 5. Loss & Accuracy 그래프 (학습 과정 기록인 history 객체 사용)
    plt.figure(figsize=(12, 5))
    
    # Loss 그래프
    plt.subplot(1, 2, 1)
    plt.plot(history.history['loss'], label='Train Loss')
    plt.plot(history.history['val_loss'], label='Validation Loss')
    plt.title('Loss Trend')
    plt.xlabel('Epochs')
    plt.ylabel('Loss')
    plt.legend()
    
    # Accuracy 그래프
    plt.subplot(1, 2, 2)
    plt.plot(history.history['accuracy'], label='Train Accuracy')
    plt.plot(history.history['val_accuracy'], label='Validation Accuracy')
    plt.title('Accuracy Trend')
    plt.xlabel('Epochs')
    plt.ylabel('Accuracy')
    plt.legend()
    
    plt.tight_layout()
    plt.show()