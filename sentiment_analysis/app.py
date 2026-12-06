
import streamlit as st
import pickle
import re
from pathlib import Path

# --------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="Sentiment Analysis",
    page_icon="😊",
    layout="wide"
)

# --------------------------------
# 2. LOAD TRAINED MODEL
# --------------------------------

BASE_DIR = Path(__file__).resolve().parent

# Check both app folder and its parent folder
MODEL_DIR = next(
    (
        folder for folder in [BASE_DIR, BASE_DIR.parent]
        if (folder / "model.pkl").exists()
        and (folder / "vectorizer.pkl").exists()
    ),
    None
)

@st.cache_resource
def load_models(model_dir):

    with open(model_dir / "model.pkl", "rb") as file:
        model = pickle.load(file)

    with open(model_dir / "vectorizer.pkl", "rb") as file:
        vectorizer = pickle.load(file)

    return model, vectorizer


if MODEL_DIR is None:
    st.error("Model files not found!")
    st.info("Please check the location of model.pkl and vectorizer.pkl.")
    st.stop()

try:
    model, vectorizer = load_models(MODEL_DIR)
except Exception as e:
    st.error(f"Unable to load model: {e}")
    st.stop()


# --------------------------------
# 3. SENTIMENT PREDICTION
# --------------------------------

def predict_sentiment(text):

    text = re.sub(r"[^a-zA-Z]", " ", str(text))
    text = text.lower()

    text_vector = vectorizer.transform([text])

    prediction = model.predict(text_vector)

    sentiment = "Positive" if prediction[0] == 1 else "Negative"

    confidence = None

    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba(text_vector)[0]
        confidence = max(probabilities) * 100

    return sentiment, confidence


# --------------------------------
# 4. STREAMLIT USER INTERFACE
# --------------------------------

st.title("😊 Sentiment Analysis App")

st.write(
    "Analyze the sentiment of your text using "
    "Machine Learning and Natural Language Processing."
)

st.divider()

st.subheader("Enter Your Text")

user_input = st.text_area(
    "Write a sentence, review, or tweet:",
    placeholder="Example: I absolutely love this product!",
    height=150
)

# --------------------------------
# 5. ANALYZE BUTTON
# --------------------------------

if st.button("🔍 Analyze Sentiment", use_container_width=True):

    if user_input.strip():

        sentiment, confidence = predict_sentiment(user_input)

        st.divider()

        st.subheader("Analysis Result")

        if sentiment == "Positive":

            st.success("😊 Positive Sentiment")

        else:

            st.error("😞 Negative Sentiment")

        if confidence is not None:
            st.metric(
                "Prediction Confidence",
                f"{confidence:.2f}%"
            )

        st.write("**Your Input:**")
        st.write(user_input)

    else:

        st.warning("Please enter some text before analyzing!")


# --------------------------------
# 6. FOOTER
# --------------------------------

st.divider()

st.caption(
    "Sentiment Analysis | Built using Python, "
    "Streamlit, TF-IDF and SGDClassifier"
)
