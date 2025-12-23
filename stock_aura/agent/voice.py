# Stock Aura - Voice Module
import speech_recognition as sr
import pyttsx3
import threading
import queue


class VoiceEngine:
    def __init__(self):
        self.recognizer = sr.Recognizer()

        # Initialize Queue for sequential speech
        self.speech_queue = queue.Queue()

        # Start worker thread
        self.worker_thread = threading.Thread(
            target=self._speech_worker,
            daemon=True
        )
        self.worker_thread.start()

    def _speech_worker(self):
        """Worker thread that processes speech requests sequentially."""
        # Initialize engine inside thread to ensure thread safety for pyttsx3
        # pyttsx3/COM on Windows often requires running in the same thread.
        # Even on Linux, keeping it in one thread is safer.
        engine = pyttsx3.init()

        # Configure Voice (Try to find a good female voice)
        try:
            voices = engine.getProperty('voices')
            for voice in voices:
                if "Zira" in voice.name or "female" in voice.name.lower():
                    engine.setProperty('voice', voice.id)
                    break
        except Exception:
            pass  # Use default if fails

        engine.setProperty('rate', 160)  # Slightly faster speech

        while True:
            text = self.speech_queue.get()
            if text is None:  # Sentinel to stop
                break

            try:
                engine.say(text)
                engine.runAndWait()
            except Exception as e:
                print(f"Voice Error: {e}")
            finally:
                self.speech_queue.task_done()

    def speak(self, text):
        """Queues the text to be spoken sequentially."""
        self.speech_queue.put(text)

    def listen(self):
        """Listens to microphone & returns text. Returns None if failed."""
        try:
            with sr.Microphone() as source:
                print("Listening...")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(
                    source,
                    timeout=5,
                    phrase_time_limit=10
                )

                print("Recognizing...")
                text = self.recognizer.recognize_google(audio)
                return text
        except sr.WaitTimeoutError:
            return None
        except Exception as e:
            print(f"Voice Error: {e}")
            return None
