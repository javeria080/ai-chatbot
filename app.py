from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import joblib
import pandas as pd
import re
import os
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

# -----------------------------
# Flask Setup
# -----------------------------
app = Flask(__name__)
app.secret_key = "your_strong_secret_key_for_session_management"

# -----------------------------
# Load AI Components
# -----------------------------
try:
    vectorizer = joblib.load("models/tfidf_vectorizer.pkl")
    model = joblib.load("models/best_model.pkl")
    TAG_QA_MAP = joblib.load("models/tag_qa_map.pkl")
    print("AI loaded successfully")
except Exception as e:
    print("ERROR loading AI:", e)
    vectorizer, model, TAG_QA_MAP = None, None, {}

# -----------------------------
# Text Preprocessing
# -----------------------------
def preprocess_text(text):
    if pd.isna(text):
        return ""
    text = str(text).lower()
    text = re.sub(r"[^a-zA-Z ]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

# -----------------------------
# Coffee Menu
# -----------------------------
COFFEE_MENU = {
    1: {"name": "Classic Latte", "price": 5.50, "image": "latte.jpg"},
    2: {"name": "Double Espresso", "price": 4.50, "image": "espresso.jpg"},
    3: {"name": "Vanilla Cappuccino", "price": 6.00, "image": "cappuccino.jpg"},
}

# -----------------------------
# Cart Helper (MATCHES HTML)
# -----------------------------
def calculate_cart_totals():
    cart = session.get("cart", [])

    item_count = sum(item["quantity"] for item in cart)
    item_total = sum(item["price"] * item["quantity"] for item in cart)
    delivery_fee = 5.00 if item_count > 0 else 0.00
    grand_total = item_total + delivery_fee

    return {
        "cart": cart,
        "item_count": item_count,
        "item_total": item_total,
        "delivery_fee": delivery_fee,
        "grand_total": grand_total,
    }

# -----------------------------
# Similarity-based Answer
# -----------------------------
def get_best_answer(user_vec, tag):
    qa_list = TAG_QA_MAP.get(tag, [])
    if not qa_list:
        return None

    questions = [q["cleaned_question"] for q in qa_list]
    answers = [q["answer"] for q in qa_list]

    q_vecs = vectorizer.transform(questions)
    sims = cosine_similarity(user_vec, q_vecs)[0]

    return answers[int(np.argmax(sims))]

# -----------------------------
# Routes
# -----------------------------
@app.route("/")
def index():
    if "cart" not in session:
        session["cart"] = []

    return render_template(
        "index.html",
        menu=COFFEE_MENU,
        totals=calculate_cart_totals()
    )

@app.route("/update_cart", methods=["POST"])
def update_cart():
    item_id = int(request.form["item_id"])
    cart = session.get("cart", [])

    for item in cart:
        if item["id"] == item_id:
            item["quantity"] += 1
            break
    else:
        cart.append({
            "id": item_id,
            "name": COFFEE_MENU[item_id]["name"],
            "price": COFFEE_MENU[item_id]["price"],
            "quantity": 1
        })

    session["cart"] = cart
    session.modified = True
    return redirect(url_for("index"))

@app.route("/checkout")
def checkout():
    return render_template("checkout.html", totals=calculate_cart_totals())

@app.route("/submit_order", methods=["POST"])
def submit_order():
    summary = calculate_cart_totals()
    summary["name"] = request.form.get("name")
    summary["address"] = request.form.get("address")
    summary["payment_type"] = request.form.get("payment_type")

    session.pop("cart", None)
    return render_template("order_confirmed.html", summary=summary)

@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json.get("message", "").strip()
    if not user_message or model is None:
        return jsonify({"response": "Bot initializing. Please wait."})

    cleaned = preprocess_text(user_message)
    user_vec = vectorizer.transform([cleaned])
    predicted_tag = model.predict(user_vec)[0]

    answer = get_best_answer(user_vec, predicted_tag)
    return jsonify({"response": answer or "Sorry, I didn’t understand that."})

# -----------------------------
# Run App
# -----------------------------
if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    app.run(debug=True)
