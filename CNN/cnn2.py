# -*- coding: utf-8 -*-
"""
Created on Thu Feb 12 15:51:06 2026

@author: 1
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
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay, roc_auc_score, roc_curve, auc
from itertools import cycle

# [1. Dataset & 2. Model 정의 - 이전과 동일]
class ECGDataset(Dataset):
    def __init__(self, excel_file, img_dir, transform=None):
        self.data_info = pd.read_excel(excel_file)
        self.img_dir = img_dir
        self.transform = transform
        self.all_files = os.listdir(img_dir)

    def __len__(self):
        return len(self.data_info)

    def __getitem__(self, idx):
        target_name = str(self.data_info.iloc[idx, 0])
        label = int(self.data_info.iloc[idx, 2])
        actual_filename = next((f for f in self.all_files if os.path.splitext(f)[0].endswith(target_name)), None)
        if actual_filename is None: raise FileNotFoundError(f"Missing: {target_name}")
        image = Image.open(os.path.join(self.img_dir, actual_filename)).convert('RGB')
        if self.transform: image = self.transform(image)
        return image, label

class ECGCNN(nn.Module):
    def __init__(self, num_classes=3):
        super(ECGCNN, self).__init__()
        self.conv1 = nn.Conv2d(3, 32, 3, padding=1); self.bn1 = nn.BatchNorm2d(32)
        self.conv2 = nn.Conv2d(32, 64, 3, padding=1); self.bn2 = nn.BatchNorm2d(64)
        self.conv3 = nn.Conv2d(64, 128, 3, padding=1); self.bn3 = nn.BatchNorm2d(128)
        self.pool = nn.MaxPool2d(2, 2)
        self.fc1 = nn.Linear(128 * 16 * 16, 512); self.dropout = nn.Dropout(0.5)
        self.fc2 = nn.Linear(512, num_classes)

    def forward(self, x):
        x = self.pool(F.relu(self.bn1(self.conv1(x))))
        x = self.pool(F.relu(self.bn2(self.conv2(x))))
        x = self.pool(F.relu(self.bn3(self.conv3(x))))
        x = x.view(x.size(0), -1); x = F.relu(self.fc1(x)); x = self.dropout(x); x = self.fc2(x)
        return x

# 3. 설정
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
EPOCHS = 10
IMG_DIR = r'C:/Users/1/Desktop/CNN/valid_50_8' # 실제 경로로 수정

transform = transforms.Compose([transforms.Resize((128, 128)), transforms.ToTensor(), transforms.Normalize((0.5,), (0.5,))])
train_loader = DataLoader(ECGDataset('C:/Users/1/Desktop/CNN/SPL_train_oversampled.xlsx', IMG_DIR, transform), batch_size=16, shuffle=True)
test_loader = DataLoader(ECGDataset('C:/Users/1/Desktop/CNN/SPL_test.xlsx', IMG_DIR, transform), batch_size=16, shuffle=False)

model = ECGCNN(num_classes=3).to(DEVICE)
criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(model.parameters(), lr=0.001)

history = {'loss': [], 'acc': []}

# 4. 학습
print(f"🚀 학습 시작...")
for epoch in range(EPOCHS):
    model.train()
    loss_sum, correct, total = 0, 0, 0
    for imgs, labels in train_loader:
        imgs, labels = imgs.to(DEVICE), labels.to(DEVICE)
        optimizer.zero_grad()
        outs = model(imgs); loss = criterion(outs, labels)
        loss.backward(); optimizer.step()
        loss_sum += loss.item()
        _, pred = torch.max(outs, 1); total += labels.size(0); correct += (pred == labels).sum().item()
    
    history['loss'].append(loss_sum/len(train_loader))
    history['acc'].append(100*correct/total)
    print(f"Epoch [{epoch+1}/{EPOCHS}] Loss: {history['loss'][-1]:.4f}, Acc: {history['acc'][-1]:.2f}%")

# 5. 평가 데이터 수집
model.eval()
all_preds, all_labels, all_probs = [], [], []
with torch.no_grad():
    for imgs, labels in test_loader:
        imgs, labels = imgs.to(DEVICE), labels.to(DEVICE)
        outs = model(imgs); probs = F.softmax(outs, dim=1); _, pred = torch.max(outs, 1)
        all_preds.extend(pred.cpu().numpy()); all_labels.extend(labels.cpu().numpy()); all_probs.extend(probs.cpu().numpy())

all_labels_np, all_probs_np = np.array(all_labels), np.array(all_probs)

# --- 6. 콘솔 지표 출력 ---
auroc_macro = roc_auc_score(all_labels_np, all_probs_np, multi_class='ovr', average='macro')
test_acc = 100 * np.sum(np.array(all_preds) == all_labels_np) / len(all_labels_np)

print("\n" + "="*30)
print("📊 최종 테스트 결과 리포트")
print("-"*30)
print(f"✅ 전체 정확도 (Accuracy): {test_acc:.2f}%")
print(f"✅ Macro AUROC: {auroc_macro:.4f}")
for i in range(3):
    fpr, tpr, _ = roc_curve((all_labels_np == i).astype(int), all_probs_np[:, i])
    print(f"   - Class {i} AUROC: {auc(fpr, tpr):.4f}")
print("="*30 + "\n")

# --- 7. 개별 그래프 출력 ---

# [그래프 1] Learning Curve (Loss & Acc)
plt.figure(figsize=(8, 5))
plt.plot(history['loss'], label='Loss', color='red', marker='o')
plt.xlabel('Epoch'); plt.ylabel('Loss'); plt.title('Training Loss')
plt.legend(); plt.grid(True); plt.show()

plt.figure(figsize=(8, 5))
plt.plot(history['acc'], label='Accuracy', color='blue', marker='o')
plt.xlabel('Epoch'); plt.ylabel('Accuracy (%)'); plt.title('Training Accuracy')
plt.legend(); plt.grid(True); plt.show()

# [그래프 2] Confusion Matrix
plt.figure(figsize=(7, 6))
cm = confusion_matrix(all_labels, all_preds)
disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=['0', '1', '2'])
disp.plot(cmap='Blues', values_format='d')
plt.title('Confusion Matrix')
plt.show()

# [그래프 3] Multi-class ROC Curves
plt.figure(figsize=(8, 6))
colors = cycle(['aqua', 'darkorange', 'cornflowerblue'])
for i, color in zip(range(3), colors):
    fpr, tpr, _ = roc_curve((all_labels_np == i).astype(int), all_probs_np[:, i])
    plt.plot(fpr, tpr, color=color, lw=2, label=f'Class {i} (AUC {auc(fpr, tpr):.2f})')
plt.plot([0, 1], [0, 1], 'k--', lw=1.5)
plt.xlabel('False Positive Rate'); plt.ylabel('True Positive Rate')
plt.title('Multi-class ROC Curves')
plt.legend(loc="lower right"); plt.grid(alpha=0.3); plt.show()