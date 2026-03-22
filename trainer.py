import pandas as pd
import numpy as np
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
import joblib

print("Loading network dataset...")
try:
    df = pd.read_csv("network_dataset.csv")
except FileNotFoundError:
    print("ERROR: network_dataset.csv not found. Run extractor.py first.")
    exit()

if len(df) < 50:
    print("FATAL ERROR: You have less than 50 flows. K-Fold Cross Validation will fail.")
    print("Go capture more data. You cannot train an AI on a 3-minute capture.")
    exit()

X = df[['duration', 'bytes_up', 'bytes_down', 'byte_ratio']]
y = df['label']

print(f"Dataset loaded: {len(df)} total flows.\n")
print("Initiating Algorithm Arena (5-Fold Cross Validation)...\n")

# Define the competitors. We constrain depths to ensure fast inference.
models = {
    "Random Forest": RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42, n_jobs=-1),
    "Gradient Boosting": GradientBoostingClassifier(n_estimators=100, max_depth=5, random_state=42),
    "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42),
    "K-Nearest Neighbors": KNeighborsClassifier(n_neighbors=5, weights='distance')
}

# Use Stratified K-Fold to ensure equal representation of Focus and Doomscroll in every split
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

best_model_name = ""
best_score = 0
best_model = None

# Evaluate each model
for name, model in models.items():
    # We use f1_macro to penalize the model if it just guesses the majority class
    scores = cross_val_score(model, X, y, cv=cv, scoring='f1_macro', n_jobs=-1)
    mean_score = np.mean(scores)
    std_dev = np.std(scores)
    
    print(f"[{name}]")
    print(f"  CV F1-Score: {mean_score:.4f} (+/- {std_dev:.4f})")
    
    if mean_score > best_score:
        best_score = mean_score
        best_model_name = name
        best_model = model

print("-" * 40)
print(f"WINNING ARCHITECTURE: {best_model_name}")
print(f"VALIDATION SCORE:     {best_score:.4f}")
print("-" * 40)

print(f"\nTraining {best_model_name} on the complete dataset to maximize knowledge...")
best_model.fit(X, y)

model_filename = "throttle_model.pkl"
joblib.dump(best_model, model_filename)
print(f"SUCCESS: Weaponized model serialized as {model_filename}")