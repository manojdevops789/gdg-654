# Stock Aura - Main Window
import customtkinter as ctk
from .styles import Colors, Fonts
from .components import ChatBubble, ActionButton, ChartWidget
import threading
from stock_aura.agent.voice import VoiceEngine
from stock_aura.agent.vision import capture_screen
from stock_aura.agent.core import agent_instance

class AppWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Managers
        self.voice = VoiceEngine()
        
        # Window Setup
        self.title("Stock Aura")
        self.geometry("450x750") # Slightly larger for charts
        self.configure(fg_color=Colors.BACKGROUND)
        
        # Floating State
        self.attributes("-topmost", True)
        self.is_expanded = True
        
        # Grid Layout
        self.grid_rowconfigure(1, weight=1) # Chat area expands
        self.grid_columnconfigure(0, weight=1)
        
        # 1. Header
        self.header = ctk.CTkFrame(self, fg_color=Colors.SECONDARY, height=50, corner_radius=0)
        self.header.grid(row=0, column=0, sticky="ew")
        
        self.title_label = ctk.CTkLabel(self.header, text="Stock Aura", font=Fonts.HEADER, text_color=Colors.TEXT_PRIMARY)
        self.title_label.pack(side="left", padx=15, pady=10)
        
        self.top_switch = ctk.CTkSwitch(
            self.header, 
            text="Float", 
            onvalue=True, 
            offvalue=False,
            command=self.toggle_topmost,
            font=Fonts.SMALL,
            text_color=Colors.TEXT_SECONDARY
        )
        self.top_switch.select() # Default on
        self.top_switch.pack(side="right", padx=10)

        # 2. Chat Area
        self.chat_area = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.chat_area.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        
        # Welcome Message
        self.add_message("Hello! I am Stock Aura. \n\nI can analyze stocks, explain concepts, and view your screen to help you learn.", is_user=False)

        # 3. Input Area
        self.input_frame = ctk.CTkFrame(self, fg_color=Colors.SECONDARY, corner_radius=0)
        self.input_frame.grid(row=2, column=0, sticky="ew")
        
        self.input_entry = ctk.CTkEntry(
            self.input_frame, 
            placeholder_text="Ask about a stock...", 
            font=Fonts.BODY,
            border_color=Colors.SECONDARY,
            fg_color=Colors.BACKGROUND
        )
        self.input_entry.pack(side="left", expand=True, fill="x", padx=10, pady=10)
        self.input_entry.bind("<Return>", self.send_text)
        
        # Buttons
        self.mic_btn = ActionButton(self.input_frame, text="Mic", width=50, command=self.start_listening)
        self.mic_btn.pack(side="left", padx=5)
        
        self.screen_btn = ActionButton(self.input_frame, text="Vision", width=60, command=self.analyze_screen)
        self.screen_btn.pack(side="left", padx=(0, 10))

    def toggle_topmost(self):
        state = self.top_switch.get()
        self.attributes("-topmost", state)
        
    def add_message(self, text, is_user=False):
        bubble = ChatBubble(self.chat_area, text=text, is_user=is_user)
        bubble.pack_bubble()
        # Auto scroll to bottom
        self.chat_area._parent_canvas.yview_moveto(1.0)
        
    def send_text(self, event=None):
        text = self.input_entry.get()
        if not text: return
        
        self.add_message(text, is_user=True)
        self.input_entry.delete(0, 'end')
        
        # Process in thread
        threading.Thread(target=self.process_agent_response, args=(text,), daemon=True).start()

    def process_agent_response(self, text, image=None):
        self.add_message("Thinking...", is_user=False)
        
        raw_response = agent_instance.analyze(text, image_input=image)
        
        # Parse XML (Simple regex or split)
        import re
        report_match = re.search(r'<report>(.*?)</report>', raw_response, re.DOTALL)
        voice_match = re.search(r'<voice>(.*?)</voice>', raw_response, re.DOTALL)
        
        display_text = report_match.group(1).strip() if report_match else raw_response
        voice_text = voice_match.group(1).strip() if voice_match else "Here is the analysis."
        
        # Check if we have chart data to display
        if agent_instance.last_analysis_data:
            data = agent_instance.last_analysis_data
            
            # Use after() to update UI from main thread
            def _plot():
                chart = ChartWidget(self.chat_area)
                chart.plot_forecast(data['history'], data['forecast'], data['symbol'])
                chart.pack(pady=5, padx=10, fill="x")
                self.add_message(display_text, is_user=False)
                
            self.after(0, _plot)
        else:
            self.add_message(display_text, is_user=False)
            
        self.voice.speak(voice_text)

    def start_listening(self):
        def _listen():
            self.add_message("Listening...", is_user=True)
            text = self.voice.listen()
            if text:
                self.input_entry.delete(0, 'end')
                self.input_entry.insert(0, text)
                self.send_text()
            else:
                self.add_message("I didn't hear anything.", is_user=False)
        
        threading.Thread(target=_listen, daemon=True).start()
        
    def analyze_screen(self):
        def _analyze():
            self.add_message("[Vision] Capturing screen...", is_user=True)
            img = capture_screen()
            self.process_agent_response("Analyze this screen context for me.", image=img)
            
        threading.Thread(target=_analyze, daemon=True).start()
