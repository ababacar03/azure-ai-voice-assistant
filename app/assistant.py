
from app.language.sentiment import analyze_sentiment
from app.rag.answer import generate_answer
from app.language.intent import detect_intent
from app.language.pii_detection import detect_pii
from app.language.key_phrases import extract_key_phrases
from app.language.entities import recognize_entities


def guess_language(text: str) -> str:
    """
    Détection simple pour les réponses sociales.
    Pour les demandes vocales, on utilisera la langue détectée
    directement par Azure Speech.
    """

    text = text.lower()

    french_words = {
        "bonjour", "salut", "merci", "bonsoir", "au revoir",
        "comment", "pourquoi", "combien", "je", "vous",
        "votre", "est", "une", "des", "les", "avec",
        "livraison", "remboursement", "prix", "commande"
    }

    english_words = {
        "hello", "hi", "hey", "thanks", "thank", "goodbye",
        "how", "why", "what", "price", "refund", "delivery",
        "order", "your", "you", "the", "is", "are", "with",
        "please", "can", "could"
    }

    words = set(text.replace("?", " ").replace("!", " ").split())

    french_score = len(words & french_words)
    english_score = len(words & english_words)

    if english_score > french_score:
        return "en"

    if french_score > english_score:
        return "fr"

    # Valeur par défaut pour ton application actuellement francophone.
    return "fr"


def get_social_response(
    intents: list[str],
    language: str = "fr"
) -> str | None:

    business_intents = [
        "reclamation",
        "remboursement",
        "suivi_livraison",
        "information_produit",
        "question_prix",
        "recommandation"
    ]

    if any(intent in business_intents for intent in intents):
        return None

    responses = {
        "fr": {
            "salutation": "Bonjour ! Comment puis-je vous aider aujourd'hui ?",
            "remerciement": "Avec plaisir ! Je suis là pour vous aider.",
            "fin_conversation": "Au revoir et à bientôt !"
        },
        "en": {
            "salutation": "Hello! How can I help you today?",
            "remerciement": "You're welcome! I'm here to help.",
            "fin_conversation": "Goodbye and see you soon!"
        }
    }

    language_responses = responses.get(language, responses["fr"])

    for intent in ["salutation", "remerciement", "fin_conversation"]:
        if intent in intents:
            return language_responses[intent]

    return None


def process_text(
    transcription: str,
    conversation_history: list,
    language: str = "auto"
) -> dict:
    """
    Traite un message client en français ou en anglais.

    language :
        - fr : français
        - en : anglais
        - auto : génération dans la langue détectée par le modèle
    """

    if not transcription or not transcription.strip():
        raise ValueError("Le message ne peut pas être vide.")

    if language not in ("fr", "en", "auto"):
        language = "auto"

    # Pour les réponses sociales, on a besoin d'une langue concrète.
    response_language = (
        guess_language(transcription)
        if language == "auto"
        else language
    )

    # 1. Détection et masquage des données personnelles
    pii_result = detect_pii(transcription)
    texte_securise = pii_result["redacted_text"]

    # 2. Détection des intentions
    intents = detect_intent(
        texte_securise,
        conversation_history=conversation_history
    )

    # 3. Analyses conditionnelles
    sentiment = None
    key_phrases = []
    entities = []

    if any(intent in ["reclamation", "remboursement"] for intent in intents):
        sentiment = analyze_sentiment(texte_securise)

    if any(intent in [
        "information_produit",
        "question_prix",
        "recommandation"
    ] for intent in intents):
        key_phrases = extract_key_phrases(texte_securise)

    if any(intent in [
        "reclamation",
        "remboursement",
        "suivi_livraison",
        "information_produit",
        "question_prix",
        "recommandation"
    ] for intent in intents):
        entities = recognize_entities(transcription)

    # 4. Génération de la réponse
    social_response = get_social_response(
        intents,
        language=response_language
    )

    if social_response:
        result = {
            "answer": social_response,
            "sources": []
        }

    elif "hors_sujet" in intents:
        if response_language == "en":
            answer = (
                "Sorry, I am a customer service assistant. "
                "I can help you with our products, prices, "
                "orders and refunds."
            )
        else:
            answer = (
                "Désolé, je suis un assistant dédié à notre service client. "
                "Je peux vous aider concernant nos produits, nos tarifs, "
                "les commandes et les remboursements."
            )

        result = {
            "answer": answer,
            "sources": []
        }

    else:
        result = generate_answer(
            texte_securise,
            intents,
            conversation_history=conversation_history,
            language=language
        )

    # 5. Mise à jour de l'historique
    conversation_history.append({
        "role": "user",
        "content": texte_securise
    })

    conversation_history.append({
        "role": "assistant",
        "content": result["answer"]
    })

    return {
        "answer": result["answer"],
        "sources": result["sources"],
        "intents": intents,
        "pii": pii_result["entities"],
        "sentiment": sentiment,
        "key_phrases": key_phrases,
        "entities": entities,
        "language": response_language
    }
