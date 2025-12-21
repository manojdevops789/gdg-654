# Stock Aura - AI Investment Desktop Assistant
# Entry Point

import customtkinter as ctk
import os
from dotenv import load_dotenv
from stock_aura.gui.app_window import AppWindow

# Load environment variables
load_dotenv()

def launch_app():
    print("Launching Main App...")
    app = AppWindow()
    app.mainloop()

def main():
    print("Initializing Stock Aura...")
    
    # Set global appearance
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("dark-blue")
    
    # Launch Auth Window first
    # Pass launch_app as callback
    from stock_aura.gui.auth_window import AuthWindow
    
    auth = AuthWindow(on_success_callback=launch_app)
    auth.mainloop()

if __name__ == "__main__":
    main()
