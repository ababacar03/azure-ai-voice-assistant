
import json
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from app.config import get_azure_token_provider, get_required_setting
from app.rag.search import hybrid_search_documents

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


def get_language_instruction(language: str) -> str:
    """Construit les consignes linguistiques de l'assistant."""

    if language == "en":
        return (
            "You are a professional customer service assistant. "
            "Always answer in English. Use clear, natural and polite English. "
            "Do not switch to French unless the customer explicitly asks you to."
        )

    if language == "fr":
        return (
            "Tu es un assistant professionnel de service client. "
            "Réponds toujours en français, de manière claire, naturelle et polie."
        )

    return (
        "You are a professional multilingual customer service assistant. "
        "Identify the language used in the customer's latest question and "
        "always answer in that same language. "
        "If the customer writes in French, answer in French. "
        "If the customer writes in English, answer in English. "
        "Do not switch languages unless the customer asks you to."
    )


def get_fallback_message(language: str) -> str:
    """Retourne un message d'absence d'information dans la bonne langue."""

    if language == "en":
        return (
            "I don't have enough information in my documentation "
            "to answer your question."
        )

    return (
        "Je ne dispose pas d'informations suffisantes "
        "dans ma base documentaire pour répondre à votre question."
    )


def generate_answer(
    question: str,
    intent: str | list[str] = "autre",
    conversation_history: list[dict] | None = None,
    language: str = "auto"
) -> dict:
    """
    Recherche les documents et génère une réponse
    en tenant compte de l'intention et de la langue du client.

    language :
        - "fr" : réponse en français
        - "en" : réponse en anglais
        - "auto" : détection de la langue par le modèle
    """

    endpoint = get_required_setting("AZURE_OPENAI_ENDPOINT")
    deployment = get_required_setting("AZURE_OPENAI_DEPLOYMENT")

    if not question or not question.strip():
        raise ValueError("La question ne peut pas être vide.")

    if language not in ("fr", "en", "auto"):
        language = "auto"

    token_provider = get_azure_token_provider()

    client = OpenAI(
        base_url=endpoint,
        api_key=token_provider
    )

    if isinstance(intent, str):
        intents = [intent]
    else:
        intents = intent or ["autre"]

    if conversation_history is None:
        conversation_history = []

    recent_history = conversation_history[-6:]

    history_context = "\n".join(
        f"{message['role']}: {message['content']}"
        for message in recent_history
    )

    search_query = question

    if history_context:
        search_query = (
            f"Historique de la conversation :\n"
            f"{history_context}\n\n"
            f"Question actuelle : {question}"
        )

    documents = hybrid_search_documents(
        search_query,
        top=3,
        intent=intents
    )

    if not documents:
        return {
            "answer": get_fallback_message(language),
            "sources": []
        }

    context = "\n\n".join(
        f"Nom du fichier : {doc['file_name']}\n"
        f"Contenu : {doc['content']}"
        for doc in documents
    )

    intent_instructions = {
        "remboursement": "Le client souhaite obtenir des informations sur un remboursement.",
        "suivi_livraison": "Le client souhaite obtenir des informations sur sa livraison ou sa commande.",
        "contact": "Le client cherche à contacter le service client.",
        "paiement": "Le client pose une question sur les moyens ou modalités de paiement.",
        "information_produit": "Le client souhaite obtenir des informations sur un produit ou un service.",
        "question_prix": "Le client souhaite connaître un prix, un tarif ou un coût.",
        "recommandation": "Le client attend un conseil ou une recommandation.",
        "reclamation": "Le client exprime une insatisfaction ou signale un problème. Adopte un ton empathique et professionnel.",
        "autre": "L'intention du client ne correspond pas aux catégories précédentes."
    }

    intent_context = "\n".join(
        intent_instructions.get(
            current_intent,
            intent_instructions["autre"]
        )
        for current_intent in intents
    )

    response = client.responses.create(
        model=deployment,
        instructions=(
            f"{get_language_instruction(language)}\n\n"
            f"Intentions détectées : {', '.join(intents)}\n"
            f"Contexte de l'intention : {intent_context}\n\n"
            "Consignes :\n"
            "- Utilise exclusivement les informations des documents fournis.\n"
            "- Vérifie que les documents répondent directement à la question.\n"
            "- Une simple proximité de thème ne suffit pas.\n"
            "- N'invente aucune information.\n"
            "- Adapte ton ton à l'intention du client.\n"
            "- Si les documents ne permettent pas de répondre, indique-le "
            "dans la langue du client et retourne une liste de sources vide.\n"
            "- Retourne uniquement les noms exacts des fichiers utilisés.\n"
            "- Tiens compte de l'historique pour comprendre les questions de suivi.\n"
            "- Réponds en priorité à la question actuelle du client.\n"
            "- Les réponses précédentes ne remplacent jamais les documents "
            "fournis comme source d'information.\n"
            "- Les documents peuvent être rédigés dans une autre langue : "
            "tu peux les comprendre et traduire les informations utiles "
            "dans la langue du client, sans modifier leur sens.\n"
        ),
        input=f"""
Historique de la conversation :
{history_context if history_context else "Aucun échange précédent."}

Question actuelle du client :
{question}

Documents disponibles :
{context}
""",
        text={
            "format": {
                "type": "json_schema",
                "name": "customer_service_answer",
                "strict": True,
                "schema": {
                    "type": "object",
                    "properties": {
                        "answer": {"type": "string"},
                        "sources": {
                            "type": "array",
                            "items": {"type": "string"}
                        }
                    },
                    "required": ["answer", "sources"],
                    "additionalProperties": False
                }
            }
        }
    )

    result = json.loads(response.output_text)

    available_sources = {
        doc["file_name"] for doc in documents
    }

    sources = list(dict.fromkeys(
        source for source in result["sources"]
        if source in available_sources
    ))

    if not sources:
        return {
            "answer": get_fallback_message(language),
            "sources": []
        }

    return {
        "answer": result["answer"],
        "sources": sources
    }
