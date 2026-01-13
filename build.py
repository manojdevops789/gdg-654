import PyInstaller.__main__
import customtkinter
import os
import platform

# Get customtkinter path to include its assets
ctk_path = os.path.dirname(customtkinter.__file__)

# Determine separator based on OS
separator = ';' if platform.system() == "Windows" else ':'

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
    f'--add-data={ctk_path}{separator}customtkinter/',
    # Add hidden imports that might be missed
    '--hidden-import=PIL',
    '--hidden-import=PIL._tkinter_finder',
    '--hidden-import=speech_recognition',
    '--hidden-import=pyttsx3.drivers',
    '--hidden-import=pyttsx3.drivers.sapi5',
    '--hidden-import=mss',
    '--hidden-import=pyaudio',
    '--hidden-import=google.generativeai',
    '--icon=stock_aura.ico'
])

print("Build Complete! Check the 'dist' folder.")
