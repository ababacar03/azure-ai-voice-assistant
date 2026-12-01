
from pathlib import Path

from app.assistant import process_text
from app.speech.speech_to_text import (
    record_audio,
    transcribe_audio_with_language
)
from app.speech.text_to_speech import text_to_speech
from app.utils.errors import get_error_message


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def main():

    audio_path = PROJECT_ROOT / "data" / "samples" / "recorded.wav"
    output_path = PROJECT_ROOT / "data" / "output" / "response.wav"

    conversation_history = []

    print("\n======================================")
    print("   AZURE AI VOICE ASSISTANT")
    print("   FRANÇAIS / ENGLISH")
    print("======================================")

    while True:

        command = input(
            "\nEntrée pour commencer une demande "
            "ou 'q' pour quitter : "
        ).strip().lower()

        if command == "q":
            print("\nFin de la conversation. À bientôt !")
            break

        etape = "Enregistrement audio"

        try:

            # 1. Enregistrement
            record_audio(str(audio_path))

            if not audio_path.exists() or audio_path.stat().st_size == 0:
                print("Erreur : aucun fichier audio valide.")
                continue

            # 2. Transcription + détection de langue
            etape = "Speech-to-Text"

            speech_result = transcribe_audio_with_language(
                str(audio_path)
            )

            transcription = speech_result["text"]
            language = speech_result["language"]

            if not transcription or not transcription.strip():
                print("Aucune parole détectée. Réessaie.")
                continue

            print("\n--- LANGUE DÉTECTÉE ---")
            print(language)

            print("\n--- TRANSCRIPTION ---")
            print(transcription)

            # 3. Traitement complet de la demande
            etape = "Traitement de la demande"

            result = process_text(
                transcription,
                conversation_history,
                language=language
            )

            print("\n--- INTENTIONS ---")
            print(result["intents"])

            print("\n--- RÉPONSE DE L'ASSISTANT ---")
            print(result["answer"])

            print("\n--- DOCUMENTS UTILISÉS ---")
            for source in result["sources"]:
                print("-", source)

            # 4. Synthèse vocale dans la langue détectée
            etape = "Text-to-Speech"

            text_to_speech(
                result["answer"],
                str(output_path),
                language=language
            )

            print("\nRéponse audio générée :", output_path)

        except Exception as error:

            print(f"\nErreur pendant l'étape : {etape}")
            print(f"Message : {get_error_message(error)}")
            print(f"Détails techniques : {error}")


if __name__ == "__main__":
    main()
