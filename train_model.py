import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
import joblib

print("Loading network dataset...")
try:
    df = pd.read_csv("network_dataset.csv")
except FileNotFoundError:
    print("ERROR: network_dataset.csv not found. Run extractor.py first.")
    exit()

if len(df) < 50:
    print("WARNING: You have very little data. The model will overfit. Consider capturing more data later.")

# 1. Define Features (X) and Target (y)
X = df[['duration', 'bytes_up', 'bytes_down', 'byte_ratio']]
y = df['label']

# 2. Split Data (80% for training, 20% for testing the model's intelligence)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

print(f"Training on {len(X_train)} flows, testing on {len(X_test)} flows...\n")

# 3. Initialize and Train the Random Forest
# We keep max_depth relatively shallow to ensure lightning-fast inference
clf = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42, n_jobs=-1)
clf.fit(X_train, y_train)

# 4. Evaluate the Model
predictions = clf.predict(X_test)

print("--- CONFUSION MATRIX ---")
# Top-Left: True Negatives (Focus predicted as Focus)
# Bottom-Right: True Positives (Doomscroll predicted as Doomscroll)
print(confusion_matrix(y_test, predictions))
print("\n--- CLASSIFICATION REPORT ---")
print(classification_report(y_test, predictions, target_names=['Focus (0)', 'Doomscroll (1)']))

# 5. Export the Model
model_filename = "throttle_model.pkl"
joblib.dump(clf, model_filename)
print(f"\nSUCCESS: Model trained and saved as {model_filename}")