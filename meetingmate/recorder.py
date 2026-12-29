import threading
import wave
from datetime import datetime
from pathlib import Path
import sounddevice as sd
from .config import RECORDINGS_DIR

class AudioRecorder:
    def __init__(self, samplerate=16000, channels=1):
        self.samplerate = samplerate
        self.channels = channels
        self.frames = []
        self.stream = None
        self.lock = threading.Lock()
        self.path = None

    def start(self):
        if self.stream is not None:
            raise RuntimeError("Recording is already running.")
        self.frames = []
        self.path = RECORDINGS_DIR / f"meeting_{datetime.now():%Y%m%d_%H%M%S}.wav"

        def callback(indata, frames, time_info, status):
            if status:
                print(status)
            with self.lock:
                self.frames.append(indata.copy())

        self.stream = sd.InputStream(samplerate=self.samplerate,
                                     channels=self.channels, dtype="int16",
                                     callback=callback)
        self.stream.start()
        return self.path

    def stop(self):
        if self.stream is None:
            return None
        self.stream.stop()
        self.stream.close()
        self.stream = None
        with self.lock:
            audio = b"".join(frame.tobytes() for frame in self.frames)
        with wave.open(str(self.path), "wb") as wav:
            wav.setnchannels(self.channels)
            wav.setsampwidth(2)
            wav.setframerate(self.samplerate)
            wav.writeframes(audio)
        return self.path
