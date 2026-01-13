# Stock Aura - Voice Module
import speech_recognition as sr
import pyttsx3
import threading
import queue

class VoiceEngine:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.engine = pyttsx3.init()
        
        # Configure Voice (Try to find a good female voice)
        voices = self.engine.getProperty('voices')
        for voice in voices:
            if "Zira" in voice.name or "female" in voice.name.lower():
                self.engine.setProperty('voice', voice.id)
                break
                
        self.engine.setProperty('rate', 160) # Slightly faster speech

        # Queue for TTS tasks
        self.queue = queue.Queue()
        # Start worker thread
        threading.Thread(target=self._worker, daemon=True).start()

    def _worker(self):
        """Worker thread to process TTS queue."""
        while True:
            text = self.queue.get()
            if text is None: # Sentinel to stop
                break
            try:
                self.engine.say(text)
                self.engine.runAndWait()
            except Exception as e:
                print(f"TTS Error: {e}")
            finally:
                self.queue.task_done()

    def speak(self, text):
        """Queues the text to be spoken."""
        self.queue.put(text)

    def listen(self):
        """Listens to the microphone and returns text. Returns None if failed."""
        try:
            with sr.Microphone() as source:
                print("Listening...")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                
                print("Recognizing...")
                text = self.recognizer.recognize_google(audio)
                return text
        except sr.WaitTimeoutError:
            return None
        except Exception as e:
            print(f"Voice Error: {e}")
            return None
