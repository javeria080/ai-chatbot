import pandas as pd
import joblib
import re
import os

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import accuracy_score
import warnings
warnings.filterwarnings("ignore", category=UserWarning)


def preprocess_text(text):
    if pd.isna(text):
        return ""
    text = str(text).lower()
    text = re.sub(r"[^a-zA-Z ]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


DATA_PATH = "data/micky_bot_dataset.csv"

if not os.path.exists(DATA_PATH):
    raise FileNotFoundError("data/micky_bot_dataset.csv not found")

df = pd.read_csv(DATA_PATH)

required_cols = {"question", "answer", "tag"}
if not required_cols.issubset(df.columns):
    raise ValueError("Dataset must contain question, answer, and tag columns")

df = df.dropna(subset=["question", "tag", "answer"]).reset_index(drop=True)
df["cleaned_question"] = df["question"].apply(preprocess_text)

MAX_SAMPLES = 10000
if len(df) > MAX_SAMPLES:
    df = df.sample(n=MAX_SAMPLES, random_state=42).reset_index(drop=True)

os.makedirs("models", exist_ok=True)

# ❌ REMOVE DATASET LIMIT (USE FULL DATASET)
# df = df.head(10000)

# -----------------------------
# Save TAG → QA records (IMPORTANT FIX)
# -----------------------------
tag_qa_map = (
    df[["tag", "cleaned_question", "answer"]]
    .groupby("tag")
    .apply(lambda x: x.to_dict("records"))
    .to_dict()
)

joblib.dump(tag_qa_map, "models/tag_qa_map.pkl")

# -----------------------------
# Train intent classifier
# -----------------------------
X = df["cleaned_question"]
y = df["tag"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.1, random_state=42
)

vectorizer = TfidfVectorizer(
    max_features=12000,
    ngram_range=(1, 1),
    min_df=2,
    dtype="float32"
)


X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

model = SGDClassifier(
    loss="log_loss",
    max_iter=8000,
    tol=1e-3,
    n_jobs=-1,
    random_state=42
)

print("Training model...")
model.fit(X_train_vec, y_train)

preds = model.predict(X_test_vec)
acc = accuracy_score(y_test, preds)
print("Accuracy:", acc)

joblib.dump(model, "models/best_model.pkl")
joblib.dump(vectorizer, "models/tfidf_vectorizer.pkl")

print("Model, vectorizer, and tag QA map saved")
