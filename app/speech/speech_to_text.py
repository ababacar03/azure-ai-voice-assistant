
import os
import threading
from pathlib import Path

import azure.cognitiveservices.speech as speechsdk
from dotenv import load_dotenv

load_dotenv()

SPEECH_KEY = os.getenv("AZURE_SPEECH_KEY")
SPEECH_REGION = os.getenv("AZURE_SPEECH_REGION")


def record_audio(output_path: str) -> str:
    import sounddevice as sd
    import soundfile as sf
    import numpy as np

    sample_rate = 44100
    audio_data = []

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    input("Appuie sur Entrée pour démarrer l'enregistrement...")

    print("Enregistrement en cours... Parle maintenant.")
    print("Appuie sur Entrée pour arrêter.")

    def callback(indata, frames, time, status):
        if status:
            print(status)
        audio_data.append(indata.copy())

    with sd.InputStream(
        device=3,
        samplerate=sample_rate,
        channels=1,
        dtype="int16",
        callback=callback
    ):
        input()

    if not audio_data:
        raise RuntimeError("Aucun audio n'a été enregistré.")

    audio = np.concatenate(audio_data, axis=0)

    sf.write(output_file, audio, sample_rate, subtype="PCM_16")

    print(f"Enregistrement sauvegardé : {output_file}")

    return str(output_file)


def transcribe_audio_with_language(audio_path: str) -> dict:
    """
    Transcrit un fichier audio et retourne également
    la langue détectée par Azure AI Speech.
    """

    if not SPEECH_KEY or not SPEECH_REGION:
        raise ValueError("Configuration Azure Speech manquante.")

    audio_file = Path(audio_path)

    if not audio_file.is_file():
        raise FileNotFoundError(
            f"Fichier audio introuvable : {audio_file.resolve()}"
        )

    speech_config = speechsdk.SpeechConfig(
        subscription=SPEECH_KEY,
        region=SPEECH_REGION
    )

    auto_detect_config = (
        speechsdk.languageconfig.AutoDetectSourceLanguageConfig(
            languages=["fr-FR", "en-US"]
        )
    )

    audio_config = speechsdk.audio.AudioConfig(
        filename=str(audio_file.resolve())
    )

    recognizer = speechsdk.SpeechRecognizer(
        speech_config=speech_config,
        auto_detect_source_language_config=auto_detect_config,
        audio_config=audio_config
    )

    transcription_parts = []
    detected_languages = set()
    done = threading.Event()
    errors = []

    def on_recognized(event):
        if event.result.reason == speechsdk.ResultReason.RecognizedSpeech:
            text = event.result.text.strip()

            language_result = (
                speechsdk.AutoDetectSourceLanguageResult(event.result)
            )

            detected_language = language_result.language

            if detected_language:
                detected_languages.add(detected_language)

            if text:
                transcription_parts.append(text)
                print(f"Reconnu : {text}")

    def on_session_stopped(event):
        done.set()

    def on_canceled(event):
        details = speechsdk.CancellationDetails(event.result)

        if details.reason == speechsdk.CancellationReason.Error:
            errors.append(details.error_details)

        done.set()

    recognizer.recognized.connect(on_recognized)
    recognizer.session_stopped.connect(on_session_stopped)
    recognizer.canceled.connect(on_canceled)

    try:
        print("Démarrage de la transcription...")

        recognizer.start_continuous_recognition_async().get()
        done.wait()

    finally:
        recognizer.stop_continuous_recognition_async().get()

    if errors:
        raise RuntimeError("Erreur Azure Speech : " + errors[0])

    transcription = " ".join(transcription_parts)

    if not transcription:
        return {
            "text": "",
            "language": "auto"
        }

    detected_language = (
        next(iter(detected_languages))
        if detected_languages
        else ""
    )

    language_mapping = {
        "fr-FR": "fr",
        "en-US": "en"
    }

    language = language_mapping.get(detected_language, "auto")

    print(f"Langue détectée : {language}")

    return {
        "text": transcription,
        "language": language
    }


def transcribe_audio(audio_path: str) -> str:
    """
    Ancienne fonction conservée pour assurer
    la compatibilité avec le reste du projet.
    """

    result = transcribe_audio_with_language(audio_path)
    return result["text"]


if __name__ == "__main__":
    audio_path = "data/samples/recorded.wav"
    record_audio(audio_path)

    result = transcribe_audio_with_language(audio_path)

    print("Transcription :", result["text"])
    print("Langue :", result["language"])
