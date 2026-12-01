import sys
import uuid
from pathlib import Path

import streamlit as st


# --------------------------------------------------
# CHEMINS DU PROJET
# --------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parent.parent

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

PROJECT_ROOT = ROOT_DIR

AUDIO_INPUT_PATH = (
    PROJECT_ROOT / "data" / "samples" / "streamlit_recorded.wav"
)

AUDIO_OUTPUT_DIR = PROJECT_ROOT / "data" / "output"


# --------------------------------------------------
# IMPORTS DU PROJET
# --------------------------------------------------

from app.assistant import process_text
from app.speech.speech_to_text import transcribe_audio_with_language
from app.speech.text_to_speech import text_to_speech


# --------------------------------------------------
# CONFIGURATION STREAMLIT
# --------------------------------------------------

st.set_page_config(
    page_title="Azure AI Voice Assistant",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded"
)



# --------------------------------------------------
# TRADUCTIONS DE L'INTERFACE
# --------------------------------------------------
TRANSLATIONS = {
 "fr": {
  "assistant":"💬 Votre assistant","language":"🌍 Langue de conversation","choose":"Choisissez votre langue :","description":"Votre assistant intelligent dédié au service client. Obtenez rapidement des informations sur les produits, les tarifs et les services de l'entreprise.",
  "features":"⚡ Fonctionnalités","voice_feature":"🎙️ Reconnaissance vocale","nlp":"🧠 Analyse du langage naturel","rag":"🔎 Recherche documentaire RAG","generation":"🤖 Génération intelligente","tts":"🔊 Synthèse vocale","activity":"📊 Votre activité","count":"Messages échangés","new":"＋ Nouvelle conversation","footer":"Projet personnel","developed":"Développé avec",
  "hero_label":"VOTRE ASSISTANT INTELLIGENT","hero_title":"Bonjour ! Comment puis-je vous aider ?","hero_desc":"Posez vos questions concernant les produits, les tarifs, les commandes et les remboursements. Notre assistant est là pour vous répondre.","available":"Assistant disponible",
  "suggest_title":"Que souhaitez-vous savoir ?","suggest_desc":"Choisissez un sujet pour commencer votre conversation.","prices":"Tarifs et offres","prices_desc":"Découvrez les prix et les différentes formules.","prices_btn":"Découvrir les tarifs →","prices_prompt":"Quels sont vos tarifs et vos différentes offres ?","delivery":"Livraison","delivery_desc":"Renseignez-vous sur les délais et le suivi.","delivery_btn":"Informations livraison →","delivery_prompt":"Quels sont les délais de livraison ?","products":"Produits et services","products_desc":"Découvrez les produits et services proposés.","products_btn":"Voir les produits →","products_prompt":"Quels sont les produits et services proposés ?","refunds":"Remboursements","refunds_desc":"Consultez les conditions et les démarches.","refunds_btn":"En savoir plus →","refunds_prompt":"Quelles sont les conditions de remboursement ?",
  "voice_title":"🎙️ Parler avec l'assistant","voice_desc":"Enregistrez votre question. Votre assistant la transcrira et vous répondra vocalement.","record":"Enregistrez votre demande :","send_voice":"🎙️ Envoyer ma demande vocale","transcribing":"🎧 Transcription de votre demande...","no_speech":"Aucune parole détectée. Réessayez.","selected":"Langue sélectionnée :","audio_error":"Une erreur est survenue lors du traitement audio :",
  "conversation":"💬 Votre conversation","empty_title":"Votre conversation commence ici","empty_desc":"Écrivez une question ou utilisez le microphone pour discuter avec votre assistant.","intents":"🧠 Intentions détectées","sources":"📚 Documents utilisés","chat":"Écrivez votre question ici...","thinking":"🤖 Votre assistant prépare sa réponse...","missing":"L'assistant n'a retourné aucune réponse.","tts_error":"La réponse écrite est disponible, mais la génération audio a échoué :","error":"Une erreur est survenue :","css_error":"Le fichier style.css est introuvable."
 },
 "en": {
  "assistant":"💬 Your assistant","language":"🌍 Conversation language","choose":"Choose your language:","description":"Your intelligent customer service assistant. Quickly get information about the company's products, prices, and services.",
  "features":"⚡ Features","voice_feature":"🎙️ Speech recognition","nlp":"🧠 Natural language processing","rag":"🔎 RAG document search","generation":"🤖 AI-powered generation","tts":"🔊 Text-to-speech","activity":"📊 Your activity","count":"Messages exchanged","new":"＋ New conversation","footer":"Personal project","developed":"Built with",
  "hero_label":"YOUR INTELLIGENT ASSISTANT","hero_title":"Hello! How can I help you?","hero_desc":"Ask questions about products, prices, orders, and refunds. Our assistant is here to help.","available":"Assistant available",
  "suggest_title":"What would you like to know?","suggest_desc":"Choose a topic to start your conversation.","prices":"Prices and plans","prices_desc":"Discover our prices and available plans.","prices_btn":"Explore prices →","prices_prompt":"What are your prices and available plans?","prices_prompt":"What are your prices and available plans?","delivery":"Delivery","delivery_desc":"Find out about delivery times and tracking.","delivery_btn":"Delivery information →","delivery_prompt":"What are your delivery times?","delivery_prompt":"What are your delivery times?","products":"Products and services","products_desc":"Discover the products and services we offer.","products_btn":"View products →","products_prompt":"What products and services do you offer?","products_prompt":"What products and services do you offer?","refunds":"Refunds","refunds_desc":"Check the conditions and how to request a refund.","refunds_btn":"Learn more →","refunds_prompt":"What are your refund conditions?","refunds_prompt":"What are your refund conditions?",
  "voice_title":"🎙️ Talk to the assistant","voice_desc":"Record your question. Your assistant will transcribe it and reply with a voice response.","record":"Record your request:","send_voice":"🎙️ Send voice request","transcribing":"🎧 Transcribing your request...","no_speech":"No speech detected. Please try again.","selected":"Selected language:","audio_error":"An error occurred while processing the audio:",
  "conversation":"💬 Your conversation","empty_title":"Your conversation starts here","empty_desc":"Type a question or use the microphone to talk to your assistant.","intents":"🧠 Detected intents","sources":"📚 Sources used","chat":"Type your question here...","thinking":"🤖 Your assistant is preparing an answer...","missing":"The assistant did not return an answer.","tts_error":"Your written answer is available, but audio generation failed:","error":"An error occurred:","css_error":"The style.css file could not be found."
 }
}
def tr(key):
    return TRANSLATIONS[st.session_state.get("selected_language", "fr")][key]

# --------------------------------------------------
# CHARGEMENT DU CSS
# --------------------------------------------------

def load_css():
    css_path = Path(__file__).parent / "styles" / "style.css"

    if not css_path.exists():
        st.warning(tr("css_error"))
        return

    with open(css_path, "r", encoding="utf-8") as file:
        css = file.read()

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True
    )



load_css()

# Correction de la visibilité du texte du sélecteur de langue
st.markdown(
    """
    <style>
    /* Texte et fond du sélecteur Streamlit */
    div[data-baseweb="select"] > div {
        background-color: #ffffff !important;
        border-color: #cbd5e1 !important;
    }

    div[data-baseweb="select"] *,
    div[data-baseweb="select"] input {
        color: #1f2937 !important;
        -webkit-text-fill-color: #1f2937 !important;
    }

    /* Options affichées dans la liste déroulante */
    ul[role="listbox"],
    ul[role="listbox"] li,
    ul[role="listbox"] li *,
    div[data-baseweb="popover"] li,
    div[data-baseweb="popover"] li * {
        color: #1f2937 !important;
        -webkit-text-fill-color: #1f2937 !important;
        background-color: #ffffff;
    }

    ul[role="listbox"] li[aria-selected="true"] {
        background-color: #e8eef9 !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# --------------------------------------------------
# INITIALISATION DE LA SESSION
# --------------------------------------------------

if "selected_language" not in st.session_state:
    st.session_state.selected_language = "fr"

if "messages" not in st.session_state:
    st.session_state.messages = []

if "conversation_history" not in st.session_state:
    st.session_state.conversation_history = []

if "audio_widget_version" not in st.session_state:
    st.session_state.audio_widget_version = 0


# --------------------------------------------------
# TRAITEMENT D'UN MESSAGE
# --------------------------------------------------

def process_user_message(user_message, generate_audio=False, language="auto"):
    """
    Envoie une question à l'assistant et enregistre
    la question ainsi que la réponse dans la session.
    La langue peut être détectée automatiquement.
    """

    if not user_message or not user_message.strip():
        return False

    # La langue choisie dans la sidebar est prioritaire.
    if language == "auto":
        language = st.session_state.get("selected_language", "fr")

    # Enregistrement de la question utilisateur
    st.session_state.messages.append({
        "role": "user",
        "content": user_message
    })

    try:
        with st.spinner(tr("thinking")):

            result = process_text(
                user_message,
                st.session_state.conversation_history,
                language=language
            )

        answer = result.get("answer", "")
        sources = result.get("sources", [])
        intents = result.get("intents", [])
        response_language = result.get("language", language)

        if not answer:
            raise ValueError(
                tr("missing")
            )

        # Génération audio facultative
        audio_path = None

        if generate_audio:
            try:
                AUDIO_OUTPUT_DIR.mkdir(
                    parents=True,
                    exist_ok=True
                )

                filename = f"response_{uuid.uuid4().hex[:8]}.wav"
                output_path = AUDIO_OUTPUT_DIR / filename

                text_to_speech(
                    answer,
                    str(output_path),
                    language=response_language
                )

                if output_path.exists():
                    audio_path = str(output_path)

            except Exception as tts_error:
                st.warning(
                    f"{tr('tts_error')} {tts_error}"
                )

        # Enregistrement de la réponse de l'assistant
        st.session_state.messages.append({
            "role": "assistant",
            "content": answer,
            "sources": sources,
            "intents": intents,
            "language": response_language,
            "audio_path": audio_path
        })

        return True

    except Exception as error:
        st.error(f"{tr('error')} {error}")
        return False


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown("""
    <div class="sidebar-brand">
        <div class="sidebar-logo">🎙️</div>
        <div>
            <h2>Azure AI</h2>
            <p>VOICE ASSISTANT</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown(f"### {tr('assistant')}")

    st.markdown("---")
    st.markdown(f"### {tr('language')}")

    language_choice = st.selectbox(
        tr("choose"),
        options=["Français", "English"],
        index=0,
        key="language_choice"
    )

    selected_language = (
        "fr" if language_choice == "Français" else "en"
    )
    st.session_state.selected_language = selected_language

    st.markdown(
        tr("description")
    )

    st.markdown("---")

    st.markdown(f"### {tr('features')}")

    st.markdown(f"""
    <div class="sidebar-feature">{tr("voice_feature")}</div>
    <div class="sidebar-feature">{tr("nlp")}</div>
    <div class="sidebar-feature">{tr("rag")}</div>
    <div class="sidebar-feature">{tr("generation")}</div>
    <div class="sidebar-feature">{tr("tts")}</div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown(f"### {tr('activity')}")

    st.metric(
        tr("count"),
        len(st.session_state.messages)
    )

    if st.button(
        tr("new"),
        use_container_width=True
    ):
        st.session_state.messages = []
        st.session_state.conversation_history = []
        st.session_state.audio_widget_version += 1
        st.rerun()

    st.markdown("---")

    st.markdown(f"""
    <div class="sidebar-footer">
        {tr("developed")}<br>
        <strong>Python & Azure AI</strong>
        <br><br>
        <span>{tr("footer")}</span>
    </div>
    """, unsafe_allow_html=True)


# --------------------------------------------------
# BANNIÈRE D'ACCUEIL
# --------------------------------------------------

st.markdown(f"""
<div class="hero">
    <div class="hero-content">
        <div class="hero-label">{tr("hero_label")}</div>
        <h1>{tr("hero_title")}</h1>
        <p>
            {tr("hero_desc")}
        </p>
        <div class="hero-status">
            <span class="status-dot"></span>
            {tr("available")}
        </div>
    </div>
    <div class="hero-icon">🤖</div>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SUGGESTIONS DE QUESTIONS
# --------------------------------------------------

if not st.session_state.messages:

    st.markdown(f"## {tr('suggest_title')}")

    st.markdown(
        f'<p class="section-description">{tr("suggest_desc")}</p>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:

        st.markdown(f"""
        <div class="suggestion-card">
            <div class="suggestion-icon">💰</div>
            <h3>{tr("prices")}</h3>
            <p>{tr("prices_desc")}</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            tr("prices_btn"),
            key="suggestion_tarifs",
            use_container_width=True
        ):
            process_user_message(
                tr("prices_prompt"),
                language=selected_language
            )

        st.markdown("<div class='card-space'></div>", unsafe_allow_html=True)

        st.markdown(f"""
        <div class="suggestion-card">
            <div class="suggestion-icon">🚚</div>
            <h3>{tr("delivery")}</h3>
            <p>{tr("delivery_desc")}</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            tr("delivery_btn"),
            key="suggestion_livraison",
            use_container_width=True
        ):
            process_user_message(
                tr("delivery_prompt"),
                language=selected_language
            )

    with col2:

        st.markdown(f"""
        <div class="suggestion-card">
            <div class="suggestion-icon">📦</div>
            <h3>{tr("products")}</h3>
            <p>{tr("products_desc")}</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            tr("products_btn"),
            key="suggestion_produits",
            use_container_width=True
        ):
            process_user_message(
                tr("products_prompt"),
                language=selected_language
            )

        st.markdown("<div class='card-space'></div>", unsafe_allow_html=True)

        st.markdown(f"""
        <div class="suggestion-card">
            <div class="suggestion-icon">💳</div>
            <h3>{tr("refunds")}</h3>
            <p>{tr("refunds_desc")}</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            tr("refunds_btn"),
            key="suggestion_remboursement",
            use_container_width=True
        ):
            process_user_message(
                tr("refunds_prompt"),
                language=selected_language
            )


# --------------------------------------------------
# INTERACTION VOCALE
# --------------------------------------------------

st.markdown("---")

st.markdown(f"## {tr('voice_title')}")

st.markdown(
    f'<p class="section-description">{tr("voice_desc")}</p>',
    unsafe_allow_html=True
)

audio_key = f"audio_input_{st.session_state.audio_widget_version}"

audio_value = st.audio_input(
    tr("record"),
    key=audio_key
)

if st.button(
    tr("send_voice"),
    disabled=audio_value is None,
    use_container_width=True
):

    try:
        AUDIO_INPUT_PATH.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # Sauvegarde de l'enregistrement
        AUDIO_INPUT_PATH.write_bytes(
            audio_value.getvalue()
        )

        with st.spinner(tr("transcribing")):

            speech_result = transcribe_audio_with_language(
                str(AUDIO_INPUT_PATH)
            )

        transcription = speech_result["text"]

        if not transcription or not transcription.strip():
            st.warning(
                tr("no_speech")
            )

        else:
            st.info(
                f"{tr('selected')} "
                f"{'English' if selected_language == 'en' else 'Français'}"
            )

            process_user_message(
                transcription,
                generate_audio=True,
                language=selected_language
            )

        # Préparation d'un nouvel enregistrement
        st.session_state.audio_widget_version += 1

    except Exception as error:
        st.error(
            f"{tr('audio_error')} {error}"
        )


# --------------------------------------------------
# AFFICHAGE DE LA CONVERSATION
# IMPORTANT : ce bloc est après les traitements
# --------------------------------------------------

st.markdown("---")
st.markdown(f"## {tr('conversation')}")

if not st.session_state.messages:

    st.markdown(f"""
    <div class="empty-chat">
        <div class="empty-chat-icon">💬</div>
        <h3>{tr("empty_title")}</h3>
        <p>{tr("empty_desc")}</p>
    </div>
    """, unsafe_allow_html=True)

else:

    for message in st.session_state.messages:

        avatar = (
            "🧑"
            if message["role"] == "user"
            else "🤖"
        )

        with st.chat_message(
            message["role"],
            avatar=avatar
        ):

            st.markdown(message["content"])

            # Intentions détectées
            if message.get("intents"):

                with st.expander(tr("intents")):
                    st.write(message["intents"])

            # Documents récupérés par le RAG
            if message.get("sources"):

                with st.expander(tr("sources")):

                    for source in message["sources"]:
                        st.write(source)

            # Réponse audio
            if message.get("audio_path"):

                audio_file = Path(message["audio_path"])

                if audio_file.exists():
                    st.audio(str(audio_file))


# --------------------------------------------------
# INTERACTION ÉCRITE
# À conserver à la fin de la page
# --------------------------------------------------

user_message = st.chat_input(
    tr("chat")
)

if user_message:

    process_user_message(
        user_message,
        language=selected_language
    )

    # Relance l'interface pour afficher la nouvelle réponse
    st.rerun()
