import threading
import sys
import wave

try:
import pyaudio
import numpy as np
import matplotlib.pyplot as plt
import speech_recognition as sr
from speech_recognition import AudioData
except ImportError as e:
print(f"Missing library: {e.name}")
print("\n???? Install command:")
print("   Windows: pip install SpeechRecognition pyaudio numpy matplotlib")
print("   MacOS: brew install portaudio && pip install SpeechRecognition pyaudio numpy matplotlib")
sys.exit(1)

stop_event = threading.Event()

def wait_for_enter():
    input()
    stop_event.set()

def record_audio(label):
    stop_event.clear()
    p = pyaudio.PyAudio()
    stream = p.open(format=pyaudio.paInt16, channels=1, rate=16000, input=True, frames_per_buffer=1024)
    frames = []

    print(f"\n???? {label}")
    print("   Press Enter to stop recording...")
    threading.Thread(target=wait_for_enter, daemon=True).start()

    print("???? Recording", end="", flush=True)
    while not stop_event.is_set():
        frames.append(stream.read(1024))

        stream.stop_stream()
        stream.close()
        width = p.get_sample_size(pyaudio.paInt16)
        p.terminate()
        return b''.join(frames), width, 16000

    def save_audio(data, rate, width, filename="recording.wav"):
        with wave.open(filename, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(width)
            wf.setframerate(rate)
            wf.writeframes(data)
        print(f"Saved: {filename}")

    def transcribe(data, rate, width):
        recognizer = sr.Recognizer()
        audio = AudioData(data, rate, width)
        try:
            text = recognizer.recognize_google(audio)
            print(f"Transcription: {text}")
        except sr.UnknownValueError:
            print("Could not understand audio")
        except sr.RequestError as e:
            print(f"API Error: {e}")

    def plot_waveform(data, rate):
        samples = np.frombuffer(data, dtype=np.int16)
        times_axis = np.linspace(0, len(samples) / rate, len(samples))
        plt.figure(figsize=(10, 4))
        plt.plot(times_axis, samples, color='blue')
        plt.title("Your Voice Waveform")
        plt.xlabel("Time (s)")
        plt.ylabel("Amplitude")
        plt.grid(True, alpha=0.3)
        plt.show()

    def main():
        print("=" * 40)
        print("Hello AI, CAN YOU HEAR ME?")
        print("=" * 40)
        print("\nSpeak into your microphone...")

        audio_data, rate, width = record_audio
        save_audio(audio_data, rate, width)
        transcribe(audio_data, rate, width)
        plot_waveform(audio_data, rate)

    if __name__ == "__main__":
        main()