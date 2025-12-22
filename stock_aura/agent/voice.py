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
        try:
            voices = self.engine.getProperty('voices')
            for voice in voices:
                if "Zira" in voice.name or "female" in voice.name.lower():
                    self.engine.setProperty('voice', voice.id)
                    break
        except Exception:
            pass  # Fallback if voice enumeration fails

        self.engine.setProperty('rate', 160)  # Slightly faster speech

        # Initialize Queue and Worker
        self.speech_queue = queue.Queue()
        threading.Thread(target=self._speech_worker, daemon=True).start()

    def _speech_worker(self):
        """Consumes speech tasks from the queue sequentially."""
        while True:
            text = self.speech_queue.get()
            if text is None:
                break

            try:
                self.engine.say(text)
                self.engine.runAndWait()
            except Exception as e:
                print(f"Voice Error: {e}")
            finally:
                self.speech_queue.task_done()

    def speak(self, text):
        """Queues the text to be spoken."""
        self.speech_queue.put(text)

    def listen(self):
        """Listens to the microphone and returns text. Returns None if fail."""
        try:
            with sr.Microphone() as source:
                print("Listening...")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(
                    source, timeout=5, phrase_time_limit=10
                )

                print("Recognizing...")
                text = self.recognizer.recognize_google(audio)
                return text
        except sr.WaitTimeoutError:
            return None
        except Exception as e:
            print(f"Voice Error: {e}")
            return None
