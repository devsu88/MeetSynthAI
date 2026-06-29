import os
from typing import Optional
from openai import OpenAI
from ..config.settings import settings

class WhisperService:
    def __init__(self):
        # We use the existing OpenAI API key
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        
    def transcribe(self, audio_file: str, batch_size: int = 16) -> str:
        """
        Transcribes audio using OpenAI's Whisper API.
        Note: The API does not natively support diarization (speaker identification) 
        in the same way local WhisperX does, but it requires zero local GPU setup.
        """
        with open(audio_file, "rb") as file:
            transcription = self.client.audio.transcriptions.create(
              model="whisper-1", 
              file=file
            )
            
        return transcription.text

