# Stock Aura - GUI Components
import customtkinter as ctk
from .styles import Colors, Fonts

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class ChartWidget(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.figure, self.ax = plt.subplots(figsize=(5, 3), dpi=100)
        self.figure.patch.set_facecolor(Colors.BACKGROUND)
        self.ax.set_facecolor(Colors.BACKGROUND)
        
        # Style the plot
        self.ax.tick_params(colors='white', which='both')
        self.ax.spines['bottom'].set_color('white')
        self.ax.spines['top'].set_color('white') 
        self.ax.spines['left'].set_color('white')
        self.ax.spines['right'].set_color('white')
        self.ax.xaxis.label.set_color('white')
        self.ax.yaxis.label.set_color('white')
        self.ax.title.set_color('white')

        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def plot_forecast(self, history, forecast, symbol):
        self.ax.clear()
        
        # Plot History (Last 45 days for better context)
        hist_len = 45
        if len(history) > hist_len:
            history = history[-hist_len:]
        
        days = range(len(history))
        
        # Gradient-like Fill (Solid for now as MPL gradient is hard in Tk)
        self.ax.fill_between(days, history, alpha=0.1, color='#00ADB5')
        self.ax.plot(days, history, label='Price Action', color='#00ADB5', linewidth=2)
        
        # "Comparative" Baseline (Simple SMA-like visual or just a flat line for context)
        # For effective visual, let's plot a linear regression trend line of history as "Trend"
        import numpy as np
        z = np.polyfit(days, history, 1)
        p = np.poly1d(z)
        self.ax.plot(days, p(days), linestyle=':', color='gray', alpha=0.5, label='Trend Baseline')

        # Plot Forecast
        forecast_days = range(len(history) - 1, len(history) + len(forecast))
        forecast_data = [history[-1]] + forecast
        
        # Forecast Style
        self.ax.plot(forecast_days, forecast_data, label='AI Projection', color='#FF2E63', linestyle='--', linewidth=2, marker='o', markersize=4)
        
        self.ax.set_title(f"{symbol} Exclusive Analysis & Forecast", fontsize=10, color='white', fontweight='bold')
        self.ax.legend(facecolor=Colors.BACKGROUND, labelcolor='white', fontsize=8, frameon=False)
        self.ax.grid(True, color='#333333', linestyle='--', alpha=0.4)
        
        # Remove spines for cleaner look
        self.ax.spines['top'].set_visible(False)
        self.ax.spines['right'].set_visible(False)
        
        self.figure.tight_layout()
        self.canvas.draw()

class ChatBubble(ctk.CTkFrame):
    def __init__(self, master, text, is_user=False, **kwargs):
        super().__init__(master, **kwargs)
        
        self.is_user = is_user
        
        # Determine colors and alignment
        bg_color = Colors.USER_BUBBLE if is_user else Colors.AGENT_BUBBLE
        text_color = "black" if is_user else Colors.TEXT_PRIMARY
        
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
