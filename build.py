import PyInstaller.__main__
import customtkinter
import os

# Get customtkinter path to include its assets
ctk_path = os.path.dirname(customtkinter.__file__)

print("Building Stock Aura Executable...")
print(f"CustomTkinter Path: {ctk_path}")

PyInstaller.__main__.run([
    'main.py',
    '--name=StockAura',
    '--noconfirm',
    '--onefile',
    '--windowed',  # No terminal window
    '--clean',
    # Add CustomTkinter data (json, themes, etc.)
    f'--add-data={ctk_path};customtkinter/',
    # Add hidden imports that might be missed
    '--hidden-import=PIL',
    '--hidden-import=PIL._tkinter_finder',
    '--hidden-import=speech_recognition',
    '--hidden-import=pyttsx3.drivers',
    '--hidden-import=pyttsx3.drivers.sapi5',
    '--hidden-import=mss',
    '--hidden-import=pyaudio',
    '--hidden-import=google.generativeai',
    '--icon=NONE' # We don't have an icon yet, default will be used
])

print("Build Complete! Check the 'dist' folder.")
