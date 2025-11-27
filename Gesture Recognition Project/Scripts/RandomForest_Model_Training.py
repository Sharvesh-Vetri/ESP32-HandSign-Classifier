import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
import pickle

# -------------------------------------------------------
# Load cleaned dataset
# -------------------------------------------------------

df = pd.read_csv("Cleaned Datasets/Cleaned_Data.csv")

# -------------------------------------------------------
# Ensure perfectly equal representation for train/test
# -------------------------------------------------------

train_list = []
test_list = []

for label, group in df.groupby("label"):
    # shuffle
    group = group.sample(frac=1, random_state=42).reset_index(drop=True)
    
    # 80-20 split PER CLASS
    n = len(group)
    n_train = int(0.8 * n)
    
    train_list.append(group.iloc[:n_train])
    test_list.append(group.iloc[n_train:])

# merge balanced splits
train_df = pd.concat(train_list).sample(frac=1, random_state=42).reset_index(drop=True)
test_df  = pd.concat(test_list).sample(frac=1, random_state=42).reset_index(drop=True)

# -------------------------------------------------------
# Prepare X and y
# -------------------------------------------------------

X_train = train_df.drop(columns=["label"]).values
y_train = train_df["label"].values

X_test  = test_df.drop(columns=["label"]).values
y_test  = test_df["label"].values

# -------------------------------------------------------
# Train Random Forest
# -------------------------------------------------------

model = RandomForestClassifier(
    n_estimators=120,
    random_state=42,
    min_samples_split=2,
    min_samples_leaf=1,
    max_depth=None
)

model.fit(X_train, y_train)

# -------------------------------------------------------
# Evaluate
# -------------------------------------------------------

y_pred = model.predict(X_test)

acc = accuracy_score(y_test, y_pred)
cm = confusion_matrix(y_test, y_pred)

print("============================================")
print(" Balanced Random Forest Performance")
print("============================================")
print(f"Train samples per class:\n{train_df['label'].value_counts()}\n")
print(f"Test samples per class:\n{test_df['label'].value_counts()}\n")

print(f"Accuracy: {acc * 100:.2f}%\n")
print("Confusion Matrix:")
print(cm)
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

# -------------------------------------------------------
# Save model
# -------------------------------------------------------

with open("Model/gesture_model.pkl", "wb") as f:
    pickle.dump(model, f)

print("\nModel saved as gesture_model.pkl")
