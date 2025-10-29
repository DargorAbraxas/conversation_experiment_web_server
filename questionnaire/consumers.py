from channels.generic.websocket import WebsocketConsumer
from datetime import datetime
import json

from .response_generation.transcribe import transcribe
from .response_generation.response_generation import generate_response
from .response_generation.generation_config import Config

### Stream
from io import BytesIO
import wave
from .response_generation.check_silero import check_sound

from pathlib import Path
class ChatConsumer(WebsocketConsumer):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.filename = None
        self.initial = True
        self.header = None
        self.frames = []

        self.audio_dir = Path.cwd().joinpath(Config.audios_dir)
        self.audio_dir.mkdir(parents=True, exist_ok=True)

    def connect(self):
        self.accept()

    def disconnect(self, close_code):
        pass

    def receive(self, text_data=None, bytes_data=None):
        if bytes_data:
            voice = check_sound(bytes_data)
            print(f"VOICE: {voice}")

            bytes_audio = BytesIO(bytes_data)
            with wave.open(bytes_audio, "rb") as audio_file:
                if self.initial and voice:
                    self.header = audio_file.getparams() 
                    self.filename = f"{self.audio_dir}/{datetime.now().strftime('%Y%m%d-%H%M%S')}.wav"
                    self.initial = False

                chunk_frames = audio_file.readframes(audio_file.getnframes())
                self.frames.append(chunk_frames)

            if not voice and not self.initial:
                print("NO MORE AUDIO")

                with wave.open(self.filename, "wb") as out_file:
                    out_file.setparams(self.header)
                    for frames in self.frames:
                        out_file.writeframes(frames)
                    
                self.frames = []
                self.header = None
                self.initial = True
                self.send(text_data=json.dumps({"type": "turn_off", "message": ""}))
                transcription = transcribe(self.filename)
                self.send(text_data=json.dumps({"type": "transcription", "message": transcription}))
                sentence = generate_response(transcription, self.send)
