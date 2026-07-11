"""
speech_module.py
------------------
Robot-er mukh - text ke manusher moto kotha te bodle spikar-e bajay.

Ekhon gTTS (Google TTS) diye shuru korchi karon eta free, offline-e voice-o
lage na, ar Bangla support kore. Pore jokhon "local accent" (Noakhali/Sylheti
style) lagbe, tokhon eikhane XTTS-v2 (Coqui) diye replace korte hobe - shudhu
speak() function-er bhitorer code change korlei cholbe, baki system-e kono
change lagbe na. Eta-i architecture-er point.
"""

import os
import tempfile
import uuid
from gtts import gTTS # pyright: ignore[reportMissingImports]
import pygame # pyright: ignore[reportMissingImports]

pygame.mixer.init()


def speak(text: str, lang: str = "bn") -> str:
    """Text ke audio-te convert kore ar play kore.
    Return kore generated audio file-er path (debug/log-er jonno).

    Note: NamedTemporaryFile() use korchi na - Windows e ota file handle
    khola rakhe, jar fole gTTS shei file-e likhte gele conflict hoy
    (file "not found" er moto error dekhay). Tai eikhane shudhu ekta
    unique filename banaye disi, kono handle na kheley.
    """
    filename = os.path.join(tempfile.gettempdir(), f"robot_speech_{uuid.uuid4().hex}.mp3")

    tts = gTTS(text=text, lang=lang)
    tts.save(filename)

    pygame.mixer.music.load(filename)
    pygame.mixer.music.play()

    return filename


def build_greeting(recognition_result: dict) -> str:
    """Face recognition-er result theke ki bolbe seta thik kore.
    - Chena hole: relation bole (jemon "amar ma aschen")
    - Na chinle: "chini na" bole
    """
    if recognition_result["recognized"]:
        relation = recognition_result["relation"]
        return f"{relation} aschen"
    return "chini na, uni ke?"


# --------------------------------------------------------------------------
# Bhobisshote local dialect/accent jog korar jonno eikhane ekta placeholder.
# XTTS-v2 emon model jeta ekta short reference audio (target dialect-er
# kichu shomoy-er recording) diye shei style-e bola shikhe jay (voice cloning).
# Tokhon eirokom hobe:
#
#   def speak_with_accent(text, reference_audio_path):
#       tts = XTTS.load_model(...)
#       audio = tts.synthesize(text, speaker_wav=reference_audio_path, language="bn")
#       play(audio)
# --------------------------------------------------------------------------