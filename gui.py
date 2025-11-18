# gui.py
import tkinter as tk
from tkinter import Canvas, Label, Button, Text, Scrollbar
import math
import webbrowser
from pathlib import Path

class AssistantPopup:
    def __init__(self, response_callback, push_to_talk_callback=None):
        self.root = tk.Tk()
        self.root.title("Nova - AI Voice Assistant")
        # Removed overrideredirect to show title bar with close, minimize, maximize
        self.root.attributes('-topmost', True)  # Always on top
        self.root.configure(bg='#1e1e1e')  # Dark background
        
        # Screen dimensions for centering
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # Set larger size to match screenshot feel
        self.width = 800
        self.height = 600
        self.root.geometry(f"{self.width}x{self.height}+{(screen_width - self.width)//2}+{(screen_height - self.height)//2}")
        
        # Canvas for drawing the circle
        self.canvas = Canvas(self.root, width=self.width, height=self.height, bg='#1e1e1e', highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Draw light cyan circle with glow effect (multiple ovals for glow)
        center_x = self.width // 2
        center_y = self.height // 2 - 50  # Slightly upper
        self.radius = 100
        for i in range(10, 0, -1):  # Glow layers
            glow_radius = self.radius + i * 2
            self.canvas.create_oval(center_x - glow_radius, center_y - glow_radius,
                                    center_x + glow_radius, center_y + glow_radius,
                                    fill='', outline='#00BFFF', width=2)  # Light blue glow
        self.canvas.create_oval(center_x - self.radius, center_y - self.radius,
                                center_x + self.radius, center_y + self.radius,
                                fill='#00BFFF', outline='#00BFFF')  # Main circle
        
        # "NOVA" text inside circle
        self.canvas.create_text(center_x, center_y, text="NOVA", font=("Arial", 24, "bold"), fill="white")
        
        # Top prompt label
        self.prompt_label = Label(self.root, text="Say 'Hey Nova' to activate", font=("Arial", 12), bg='#1e1e1e', fg='gray')
        self.prompt_label.place(x=center_x, y=50, anchor='center')
        
        # Status label
        self.label = Label(self.root, text="Listening...", font=("Arial", 14), bg='#1e1e1e', fg='white')
        self.label.place(x=center_x, y=center_y + self.radius + 50, anchor='center')
        
        # Response label (chat bubble style)
        self.response_frame = tk.Frame(self.root, bg='#2a2a2a', bd=2)  # Dark bubble
        self.response_frame.place(x=center_x, y=self.height - 100, anchor='center')
        self.response_label = Label(self.response_frame, text="", font=("Arial", 12), bg='#2a2a2a', fg='white', wraplength=600, padx=10, pady=5)
        self.response_label.pack()

        # Push-to-talk button
        self.p2t_button = Button(self.root, text="Push to Talk", command=self._on_push_to_talk, bg='#00BFFF', fg='white')
        self.p2t_button.place(x=20, y=self.height - 60)

        # Close button (optional, since title bar has close)
        self.close_button = Button(self.root, text="Close", command=self.root.quit, bg='#1e1e1e', fg='white')
        self.close_button.place(x=self.width - 100, y=20)
        
        self.response_callback = response_callback
        # optional external push-to-talk handler
        self.push_to_talk_callback = push_to_talk_callback
        self.root.withdraw()  # Hide initially

        # Animation parameters
        self.scale = 0.1  # Start small for circle animation
    
    def animate_in(self):
        if self.scale < 1.0:
            self.scale += 0.1
            # Redraw circle with scaling (simplified)
            self.root.after(50, self.animate_in)
    
    def show(self):
        self.scale = 0.1
        self.root.deiconify()
        self.animate_in()
        self.prompt_label.config(text="Say 'Hey Nova' to activate")
        self.response_label.config(text="Assistant: Say 'Hey Nova' to wake me up")
    
    def update_status(self, text):
        self.label.config(text=text)
        self.root.update()
    
    def show_response(self, response):
        self.response_label.config(text=f"Assistant: {response}")
        self.root.update()
        self.response_callback(response)
    
    def hide(self):
        self.root.withdraw()
    
    def run(self):
        self.root.mainloop()

    def _on_push_to_talk(self):
        """Called when the push-to-talk button is pressed."""
        # Visual feedback
        try:
            self.update_status("Listening (push-to-talk)...")
            if callable(self.push_to_talk_callback):
                self.push_to_talk_callback()
        except Exception as e:
            print("Push-to-talk handler error:", e)
            self.update_status("Error starting listening")