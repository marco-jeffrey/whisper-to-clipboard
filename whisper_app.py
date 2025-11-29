import rumps
import sounddevice as sd
import numpy as np
import mlx_whisper
import pyperclip
from pynput import keyboard
import threading
import os
import tomllib
from pathlib import Path

class WhisperApp(rumps.App):
    def __init__(self):
        super(WhisperApp, self).__init__("Whisper", icon=None)
        self.is_recording = False
        self.recording_thread = None
        self.stop_recording_event = threading.Event()
        self.audio_data = []
        self.samplerate = 16000  # Whisper expects 16kHz
        
        # Menu items
        self.menu = ["Status: Idle", "Quit"]
        
        # Global Hotkey Listener
        # Using Cmd+F1 as default
        # Load configuration
        config_path = Path(__file__).with_name('config.toml')
        with open(config_path, 'rb') as f:
            config = tomllib.load(f)
        shortcut = config.get('shortcut', '<cmd>+<f1>')
        self.model_path = config.get('model', 'mlx-community/whisper-large-v3-turbo')
        self.listener = keyboard.GlobalHotKeys({
            shortcut: self.toggle_recording
        })
        self.listener.start()
        
        # Preload model (optional, but good for first-run speed)
        # model_path is now set from config above
        print(f"Loading model: {self.model_path}...")
        # We don't strictly need to 'load' it here as mlx_whisper handles it, 
        # but running a dummy transcription warms it up.
        try:
            mlx_whisper.transcribe(np.zeros(16000), path_or_hf_repo=self.model_path)
            print("Model loaded and warmed up.")
        except Exception as e:
            print(f"Error warming up model: {e}")

    def toggle_recording(self):
        if self.is_recording:
            self.stop_recording()
        else:
            self.start_recording()

    def start_recording(self):
        self.is_recording = True
        self.title = "🔴 Rec"
        self.menu["Status: Idle"].title = "Status: Recording..."
        self.audio_data = []
        self.stop_recording_event.clear()
        
        def record():
            with sd.InputStream(samplerate=self.samplerate, channels=1, callback=self.audio_callback):
                self.stop_recording_event.wait()
        
        self.recording_thread = threading.Thread(target=record)
        self.recording_thread.start()
        print("Recording started...")

    def stop_recording(self):
        if not self.is_recording:
            return
            
        self.is_recording = False
        self.title = "🟡 Proc"
        self.menu["Status: Idle"].title = "Status: Transcribing..."
        self.stop_recording_event.set()
        self.recording_thread.join()
        
        print("Recording stopped. Transcribing...")
        
        # Process audio in a separate thread to not block UI
        threading.Thread(target=self.transcribe_audio).start()

    def audio_callback(self, indata, frames, time, status):
        if status:
            print(status)
        self.audio_data.append(indata.copy())

    def transcribe_audio(self):
        if not self.audio_data:
            self.reset_ui()
            return

        # Concatenate audio data
        audio_np = np.concatenate(self.audio_data, axis=0)
        
        # Flatten if necessary (sounddevice returns [frames, channels])
        if audio_np.ndim > 1:
            audio_np = audio_np.flatten()
            
        # Normalize to float32 range [-1, 1] if not already
        # sounddevice with float32 is usually already normalized, but good to check if clipping
        
        try:
            # Transcribe
            result = mlx_whisper.transcribe(
                audio_np, 
                path_or_hf_repo=self.model_path,
                language="en" # Defaulting to English as requested
            )
            text = result["text"].strip()
            
            if text:
                pyperclip.copy(text)
                os.system('afplay /System/Library/Sounds/Glass.aiff')
                rumps.notification("Whisper", "Copied to Clipboard", text)
                print(f"Transcribed: {text}")
            else:
                print("No text detected.")
                
        except Exception as e:
            rumps.notification("Whisper Error", "Transcription failed", str(e))
            print(f"Error: {e}")
            
        self.reset_ui()

    def reset_ui(self):
        self.title = "W" # Or some icon
        self.menu["Status: Idle"].title = "Status: Idle"

if __name__ == "__main__":
    app = WhisperApp()
    app.run()