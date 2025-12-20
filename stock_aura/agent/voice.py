# Stock Aura - Voice Module
import speech_recognition as sr
import pyttsx3
import threading

class VoiceEngine:
    def __init__(self, preferred_voice=None, gender=None):
        self.recognizer = sr.Recognizer()
        try:
            self.engine = pyttsx3.init()
        except Exception as e:
            print(f"Warning: Could not initialize TTS engine: {e}")
            self.engine = None
            return

        self.configure_voice(preferred_voice, gender)
        if self.engine:
            self.engine.setProperty('rate', 160) # Slightly faster speech

    def configure_voice(self, preferred_voice=None, gender=None):
        """
        Configures the voice based on preference.
        :param preferred_voice: Name (or part of name) of the voice to select.
        :param gender: 'male' or 'female' preference.
        """
        if not self.engine:
            return

        try:
            voices = self.engine.getProperty('voices')
        except Exception as e:
            print(f"Warning: Could not get voices: {e}")
            return

        selected_voice = None

        # 1. Try to match specific name if provided
        if preferred_voice:
            for voice in voices:
                if preferred_voice.lower() in voice.name.lower():
                    selected_voice = voice
                    break
        
        # 2. If no name match (or no name provided), try to match gender
        if not selected_voice and gender:
            for voice in voices:
                # Check gender attribute if available (pyttsx3 sometimes exposes this)
                voice_gender = getattr(voice, 'gender', None)
                if voice_gender and str(voice_gender).lower() == gender.lower():
                    selected_voice = voice
                    break
                
                # Check name for gender keywords
                if gender.lower() in voice.name.lower():
                    selected_voice = voice
                    break

        # 3. Default Heuristics (Backward Compatibility)
        # If no specific preference was given (or found), try to find a "good" female voice like Zira
        if not selected_voice and not preferred_voice and not gender:
             for voice in voices:
                if "Zira" in voice.name or "female" in voice.name.lower():
                    selected_voice = voice
                    break

        if selected_voice:
            try:
                self.engine.setProperty('voice', selected_voice.id)
                # print(f"Voice set to: {selected_voice.name}")
            except Exception as e:
                print(f"Error setting voice: {e}")
        # else:
            # print("Using default system voice.")

    def list_voices(self):
        """Returns a list of available voices."""
        if not self.engine:
            return []
        try:
            return self.engine.getProperty('voices')
        except:
            return []

    def speak(self, text):
        """Speaks the text in a separate thread to avoid blocking."""
        if not self.engine:
            print(f"TTS Engine not available. Would say: {text}")
            return

        def _speak():
            try:
                self.engine.say(text)
                self.engine.runAndWait()
            except Exception as e:
                print(f"TTS Error: {e}")
        
        threading.Thread(target=_speak, daemon=True).start()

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
