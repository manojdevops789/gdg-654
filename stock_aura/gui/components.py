# Stock Aura - GUI Components
import customtkinter as ctk
from .styles import Colors, Fonts

class ChatBubble(ctk.CTkFrame):
    def __init__(self, master, text, is_user=False, **kwargs):
        super().__init__(master, **kwargs)
        
        self.is_user = is_user
        
        # Determine colors and alignment
        bg_color = Colors.USER_BUBBLE if is_user else Colors.AGENT_BUBBLE
        text_color = "black" if is_user else Colors.TEXT_PRIMARY
        alignment = "e" if is_user else "w"  # East (right) for user, West (left) for agent
        
        self.configure(fg_color=bg_color, corner_radius=15)
        
        # Message Text
        self.label = ctk.CTkLabel(
            self, 
            text=text, 
            font=Fonts.BODY, 
            text_color=text_color,
            wraplength=300,  # Wrap text to fit window
            justify="left"
        )
        self.label.pack(padx=10, pady=8)

    def update_text(self, new_text):
        self.label.configure(text=new_text)
        
    def pack_bubble(self):
        # Pack with padding to simulate left/right alignment
        padx = (50, 10) if self.is_user else (10, 50)
        self.pack(pady=5, padx=padx, anchor="e" if self.is_user else "w", fill="x")

class ActionButton(ctk.CTkButton):
    def __init__(self, master, text, command, icon=None, **kwargs):
        super().__init__(
            master, 
            text=text, 
            command=command,
            fg_color=Colors.ACCENT, 
            hover_color="#008c93",
            font=Fonts.SMALL,
            corner_radius=8,
            height=32,
            **kwargs
        )
