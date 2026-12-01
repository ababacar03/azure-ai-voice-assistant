
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from app.config import get_azure_token_provider, get_required_setting

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


def generate_embedding(text: str) -> list:
    """
    Transforme un texte en vecteur numérique
    avec Azure OpenAI Embeddings.
    """

    endpoint = get_required_setting("AZURE_OPENAI_ENDPOINT")
    deployment = get_required_setting(
        "AZURE_OPENAI_EMBEDDING_DEPLOYMENT"
    )

    if not text or not text.strip():
        raise ValueError("Le texte à vectoriser est vide.")

    token_provider = get_azure_token_provider()

    client = OpenAI(
        base_url=endpoint,
        api_key=token_provider
    )

    response = client.embeddings.create(
        model=deployment,
        input=text
    )

    return response.data[0].embedding
