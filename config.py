"""
==========================================================
Configuration
==========================================================
"""

import os
import mlflow
from dotenv import load_dotenv
from langchain_groq import ChatGroq

# ==========================================================
# Load Environment Variables
# ==========================================================

load_dotenv()

# ==========================================================
# API Keys
# ==========================================================

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError(
        "GROQ_API_KEY not found. Please add it to your .env file."
    )

# ==========================================================
# Model Configuration
# ==========================================================

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "llama-3.1-8b-instant"
)

TEMPERATURE = float(os.getenv("TEMPERATURE", "0.2"))

# ==========================================================
# Create LLM
# ==========================================================

llm = ChatGroq(
    groq_api_key=GROQ_API_KEY,
    model=GROQ_MODEL,
    temperature=TEMPERATURE,
)

# ==========================================================
# MLflow Configuration
# ==========================================================

MLFLOW_ENABLED = True

MLFLOW_TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db")
MLFLOW_EXPERIMENT   = os.getenv("MLFLOW_EXPERIMENT",    "Agentic_AI_Assistant")

try:

    mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
    mlflow.set_experiment(MLFLOW_EXPERIMENT)

except Exception as e:

    print(f"[Config] MLflow disabled: {e}")
    MLFLOW_ENABLED = False
