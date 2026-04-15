# -*- coding: utf-8 -*-
"""
Created on Thu Feb 12 14:59:58 2026

@author: rladb
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms
from PIL import Image
import pandas as pd
import os

# 1. 커스텀 데이터셋 정의 (파일명 매칭 로직 개선)
class ECGDataset(Dataset):
    def __init__(self, excel_file, img_dir, transform=None):
        self.data_info = pd.read_excel(excel_file)
        self.img_dir = img_dir
        self.transform = transform
        # 폴더 내 모든 파일 리스트를 미리 가져와서 속도를 높입니다.
        self.all_files = os.listdir(img_dir)

    def __len__(self):
        return len(self.data_info)

    def __getitem__(self, idx):
        # 엑셀 1열의 이름을 문자열로 가져옴 (예: "12345")
        target_name = str(self.data_info.iloc[idx, 0])
        label = int(self.data_info.iloc[idx, 2])
        
        # 폴더 내 파일들 중 target_name으로 끝나는 파일 찾기
        # 확장자(.png, .jpg 등)를 고려하여 매칭합니다.
        actual_filename = None
        for f in self.all_files:
            # 파일명에서 확장자를 제외한 부분이 target_name으로 끝나는지 확인
            name_without_ext = os.path.splitext(f)[0]
            if name_without_ext.endswith(target_name):
                actual_filename = f
                break
        
        if actual_filename is None:
            raise FileNotFoundError(f"❌ 엑셀의 '{target_name}'를 포함하는 파일을 {self.img_dir}에서 찾을 수 없습니다.")

        img_path = os.path.join(self.img_dir, actual_filename)
        image = Image.open(img_path).convert('RGB')
        
        if self.transform:
            image = self.transform(image)
        return image, label

# --- 이후 CNN 모델 정의 및 학습 로프는 이전과 동일합니다 ---



# 2. CNN 모델 설계 (3x3 필터, Padding=1, 다중분류)
class ECGCNN(nn.Module):
    def __init__(self, num_classes=3):
        super(ECGCNN, self).__init__()
        # Conv 레이어: (입력채널, 출력채널, 필터크기, 스트라이드, 패딩)
        self.conv1 = nn.Conv2d(3, 32, kernel_size=3, padding=1) 
        self.bn1 = nn.BatchNorm2d(32)
        self.conv2 = nn.Conv2d(32, 64, kernel_size=3, padding=1)
        self.bn2 = nn.BatchNorm2d(64)
        self.conv3 = nn.Conv2d(64, 128, kernel_size=3, padding=1)
        self.bn3 = nn.BatchNorm2d(128)
        
        self.pool = nn.MaxPool2d(2, 2)
        
        # Fully Connected 레이어 (입력 크기는 128x128 이미지 기준)
        # 128 -> (pool) 64 -> (pool) 32 -> (pool) 16
        self.fc1 = nn.Linear(128 * 16 * 16, 512)
        self.dropout = nn.Dropout(0.5)
        self.fc2 = nn.Linear(512, num_classes) # 최종 출력 3개

    def forward(self, x):
        x = self.pool(F.relu(self.bn1(self.conv1(x))))
        x = self.pool(F.relu(self.bn2(self.conv2(x))))
        x = self.pool(F.relu(self.bn3(self.conv3(x))))
        
        x = x.view(x.size(0), -1) # Flatten
        x = F.relu(self.fc1(x))
        x = self.dropout(x)
        x = self.fc2(x) # Softmax는 CrossEntropyLoss에서 수행하므로 생략
        return x

# 3. 하이퍼파라미터 및 데이터 로더 설정
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
BATCH_SIZE = 16
LEARNING_RATE = 0.001
EPOCHS = 10
IMG_DIR = 'C:/Users/1/Desktop/CNN/valid_50_8' # 정제된 이미지 폴더 경로

transform = transforms.Compose([
    transforms.Resize((128, 128)),
    transforms.ToTensor(),
    transforms.Normalize((0.5,), (0.5,))
])

train_dataset = ECGDataset('C:/Users/1/Desktop/CNN/SPL_train.xlsx', IMG_DIR, transform=transform)
test_dataset = ECGDataset('C:/Users/1/Desktop/CNN/SPL_test.xlsx', IMG_DIR, transform=transform)

train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True)
test_loader = DataLoader(test_dataset, batch_size=BATCH_SIZE, shuffle=False)

# 4. 모델, 손실함수, 최적화 도구 선언
model = ECGCNN(num_classes=3).to(DEVICE)
criterion = nn.CrossEntropyLoss() # 다중 분류용 (Softmax 내장)
optimizer = optim.Adam(model.parameters(), lr=LEARNING_RATE)

# 5. 학습 루프
print(f"🚀 학습 시작 (Device: {DEVICE})")
for epoch in range(EPOCHS):
    model.train()
    train_loss = 0.0
    for images, labels in train_loader:
        images, labels = images.to(DEVICE), labels.to(DEVICE)
        
        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()
        
        train_loss += loss.item()
    
    print(f"Epoch [{epoch+1}/{EPOCHS}] Loss: {train_loss/len(train_loader):.4f}")

# 6. 테스트 및 정확도 확인
model.eval()
correct = 0
total = 0
with torch.no_grad():
    for images, labels in test_loader:
        images, labels = images.to(DEVICE), labels.to(DEVICE)
        outputs = model(images)
        _, predicted = torch.max(outputs, 1) # 확률이 가장 높은 인덱스 추출
        total += labels.size(0)
        correct += (predicted == labels).sum().item()

print(f"\n✅ 최종 테스트 정확도: {100 * correct / total:.2f}%")
