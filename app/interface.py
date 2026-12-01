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
# CHARGEMENT DU CSS
# --------------------------------------------------

def load_css():
    css_path = Path(__file__).parent / "styles" / "style.css"

    if not css_path.exists():
        st.warning("Le fichier style.css est introuvable.")
        return

    with open(css_path, "r", encoding="utf-8") as file:
        css = file.read()

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True
    )


load_css()


# --------------------------------------------------
# INITIALISATION DE LA SESSION
# --------------------------------------------------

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
        with st.spinner("🤖 Votre assistant prépare sa réponse..."):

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
                "L'assistant n'a retourné aucune réponse."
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
                    "La réponse écrite est disponible, "
                    f"mais la génération audio a échoué : {tts_error}"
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
        st.error(f"Une erreur est survenue : {error}")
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

    st.markdown("### 💬 Votre assistant")

    st.markdown("---")
    st.markdown("### 🌍 Langue de conversation")

    language_choice = st.selectbox(
        "Choisissez votre langue :",
        options=["Français", "English"],
        index=0,
        key="language_choice"
    )

    selected_language = (
        "fr" if language_choice == "Français" else "en"
    )
    st.session_state.selected_language = selected_language

    st.markdown(
        "Votre assistant intelligent dédié au service client. "
        "Obtenez rapidement des informations sur les produits, "
        "les tarifs et les services de l'entreprise."
    )

    st.markdown("---")

    st.markdown("### ⚡ Fonctionnalités")

    st.markdown("""
    <div class="sidebar-feature">🎙️ Reconnaissance vocale</div>
    <div class="sidebar-feature">🧠 Analyse du langage naturel</div>
    <div class="sidebar-feature">🔎 Recherche documentaire RAG</div>
    <div class="sidebar-feature">🤖 Génération intelligente</div>
    <div class="sidebar-feature">🔊 Synthèse vocale</div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("### 📊 Votre activité")

    st.metric(
        "Messages échangés",
        len(st.session_state.messages)
    )

    if st.button(
        "＋ Nouvelle conversation",
        use_container_width=True
    ):
        st.session_state.messages = []
        st.session_state.conversation_history = []
        st.session_state.audio_widget_version += 1
        st.rerun()

    st.markdown("---")

    st.markdown("""
    <div class="sidebar-footer">
        Développé avec<br>
        <strong>Python & Azure AI</strong>
        <br><br>
        <span>Projet personnel</span>
    </div>
    """, unsafe_allow_html=True)


# --------------------------------------------------
# BANNIÈRE D'ACCUEIL
# --------------------------------------------------

st.markdown("""
<div class="hero">
    <div class="hero-content">
        <div class="hero-label">VOTRE ASSISTANT INTELLIGENT</div>
        <h1>Bonjour ! Comment puis-je vous aider ?</h1>
        <p>
            Posez vos questions concernant les produits, les tarifs,
            les commandes et les remboursements.
            Notre assistant est là pour vous répondre.
        </p>
        <div class="hero-status">
            <span class="status-dot"></span>
            Assistant disponible
        </div>
    </div>
    <div class="hero-icon">🤖</div>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SUGGESTIONS DE QUESTIONS
# --------------------------------------------------

if not st.session_state.messages:

    st.markdown("## Que souhaitez-vous savoir ?")

    st.markdown(
        '<p class="section-description">'
        'Choisissez un sujet pour commencer votre conversation.'
        '</p>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("""
        <div class="suggestion-card">
            <div class="suggestion-icon">💰</div>
            <h3>Tarifs et offres</h3>
            <p>Découvrez les prix et les différentes formules.</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            "Découvrir les tarifs →",
            key="suggestion_tarifs",
            use_container_width=True
        ):
            process_user_message(
                "Quels sont vos tarifs et vos différentes offres ?",
                language=selected_language
            )

        st.markdown("<div class='card-space'></div>", unsafe_allow_html=True)

        st.markdown("""
        <div class="suggestion-card">
            <div class="suggestion-icon">🚚</div>
            <h3>Livraison</h3>
            <p>Renseignez-vous sur les délais et le suivi.</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            "Informations livraison →",
            key="suggestion_livraison",
            use_container_width=True
        ):
            process_user_message(
                "Quels sont les délais de livraison ?",
                language=selected_language
            )

    with col2:

        st.markdown("""
        <div class="suggestion-card">
            <div class="suggestion-icon">📦</div>
            <h3>Produits et services</h3>
            <p>Découvrez les produits et services proposés.</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            "Voir les produits →",
            key="suggestion_produits",
            use_container_width=True
        ):
            process_user_message(
                "Quels sont les produits et services proposés ?",
                language=selected_language
            )

        st.markdown("<div class='card-space'></div>", unsafe_allow_html=True)

        st.markdown("""
        <div class="suggestion-card">
            <div class="suggestion-icon">💳</div>
            <h3>Remboursements</h3>
            <p>Consultez les conditions et les démarches.</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            "En savoir plus →",
            key="suggestion_remboursement",
            use_container_width=True
        ):
            process_user_message(
                "Quelles sont les conditions de remboursement ?",
                language=selected_language
            )


# --------------------------------------------------
# INTERACTION VOCALE
# --------------------------------------------------

st.markdown("---")

st.markdown("## 🎙️ Parler avec l'assistant")

st.markdown(
    '<p class="section-description">'
    'Enregistrez votre question. Votre assistant la transcrira '
    'et vous répondra vocalement.'
    '</p>',
    unsafe_allow_html=True
)

audio_key = f"audio_input_{st.session_state.audio_widget_version}"

audio_value = st.audio_input(
    "Enregistrez votre demande :",
    key=audio_key
)

if st.button(
    "🎙️ Envoyer ma demande vocale",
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

        with st.spinner("🎧 Transcription de votre demande..."):

            speech_result = transcribe_audio_with_language(
                str(AUDIO_INPUT_PATH)
            )

        transcription = speech_result["text"]

        if not transcription or not transcription.strip():
            st.warning(
                "Aucune parole détectée. Réessayez."
            )

        else:
            st.info(
                f"Langue sélectionnée : "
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
            f"Une erreur est survenue lors du traitement audio : {error}"
        )


# --------------------------------------------------
# AFFICHAGE DE LA CONVERSATION
# IMPORTANT : ce bloc est après les traitements
# --------------------------------------------------

st.markdown("---")
st.markdown("## 💬 Votre conversation")

if not st.session_state.messages:

    st.markdown("""
    <div class="empty-chat">
        <div class="empty-chat-icon">💬</div>
        <h3>Votre conversation commence ici</h3>
        <p>
            Écrivez une question ou utilisez le microphone
            pour discuter avec votre assistant.
        </p>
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

                with st.expander("🧠 Intentions détectées"):
                    st.write(message["intents"])

            # Documents récupérés par le RAG
            if message.get("sources"):

                with st.expander("📚 Documents utilisés"):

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
    "Écrivez votre question ici..."
)

if user_message:

    process_user_message(
        user_message,
        language=selected_language
    )

    # Relance l'interface pour afficher la nouvelle réponse
    st.rerun()
