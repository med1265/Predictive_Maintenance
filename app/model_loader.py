import joblib
import os

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

MODEL_PATH = os.path.join(
    BASE_DIR,
    "models",
    "best_model.pkl"
)

INFO_PATH = os.path.join(
    BASE_DIR,
    "models",
    "model_information.pkl"
)

# Chargement du modèle
model = joblib.load(MODEL_PATH)

# Chargement des informations
model_information = joblib.load(INFO_PATH)

# Seuil de décision
threshold = model_information["threshold"]

print("Machine Learning model loaded!")