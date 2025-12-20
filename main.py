# Stock Aura - AI Investment Desktop Assistant
# Entry Point

import customtkinter as ctk
import os
from dotenv import load_dotenv
from stock_aura.gui.app_window import AppWindow

# Load environment variables
load_dotenv()

def main():
    print("Initializing Stock Aura...")
    
    # Set global appearance
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("dark-blue")
    
    # Launch Window
    app = AppWindow()
    print("Stock Aura Running...")
    app.mainloop()

if __name__ == "__main__":
    main()
