import customtkinter as ctk
from tkinter import Canvas
from PIL import Image, ImageDraw, ImageFont, ImageTk, ImageColor
import math


# ========== Helper: Create Gradient Text Image ==========
def create_gradient_text(
    text,
    font_path="arialbd.ttf",
    font_size=80,
    gradient_colors=("#69b7ff", "#b16bff"),
    padding=20
):
    try:
        font = ImageFont.truetype(font_path, font_size)
    except Exception:
        font = ImageFont.load_default()

    temp_img = Image.new("RGB", (10, 10))
    draw = ImageDraw.Draw(temp_img)
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width, text_height = bbox[2] - bbox[0], bbox[3] - bbox[1]

    width = text_width + padding * 2
    height = text_height + padding * 2

    img = Image.new("RGBA", (width, height))
    draw = ImageDraw.Draw(img)

    # gradient
    (r1, g1, b1) = ImageColor.getrgb(gradient_colors[0])
    (r2, g2, b2) = ImageColor.getrgb(gradient_colors[1])

    for y in range(height):
        ratio = y / max(1, height - 1)
        r = int(r1 + (r2 - r1) * ratio)
        g = int(g1 + (g2 - g1) * ratio)
        b = int(b1 + (b2 - b1) * ratio)
        draw.line([(0, y), (width, y)], fill=(r, g, b))

    mask = Image.new("L", (width, height))
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.text((padding, padding), text, font=font, fill=255)

    img.putalpha(mask)
    return ImageTk.PhotoImage(img)


# ========== AssistantPopup Class ==========
class AssistantPopup:
    def __init__(self, speak, response_callback, push_to_talk_callback=None):

        self.speak = speak
        self.response_callback = response_callback
        self.push_to_talk_callback = push_to_talk_callback

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.app = ctk.CTk()
        self.app.title("NOVA - AI Voice Assistant")
        self.app.geometry("700x700")
        self.app.resizable(False, False)
        self.app.configure(fg_color="#131323")

        # Start hidden
        self.app.withdraw()

        # Always on top
        self.app.attributes("-topmost", True)

        # Title
        self.gradient_title = create_gradient_text(
            "NOVA", font_size=100, gradient_colors=("#00b0ff", "#b388ff"), padding=30
        )

        self.title_label = ctk.CTkLabel(self.app, text="", image=self.gradient_title)
        self.title_label.pack(pady=(50, 0))

        # Subtitle
        self.prompt_label = ctk.CTkLabel(
            self.app,
            text='Say "Hey Nova" or press Push-to-Talk',
            font=("Poppins", 14),
            text_color="#ffffff"
        )
        self.prompt_label.pack(pady=(10, 20))

        # Status
        self.status_label = ctk.CTkLabel(
            self.app,
            text="Idle",
            font=("Poppins", 14),
            text_color="#f1f1f1"
        )
        self.status_label.pack(pady=(0, 10))

        # Glow canvas
        self.canvas = Canvas(self.app, bg="#131323", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.glow_colors = ["#8a2be2", "#b388ff", "#7e57c2"]
        self.frame = 0
        self.animate_glow()

        # Nova button
        self.nova_button = ctk.CTkButton(
            self.app,
            text="NOVA",
            width=150,
            height=150,
            font=("Sens Serif Bold", 30),
            fg_color=("#9494f7", "#cb8bff"),
            hover_color=("#c8a8ff", "#a6b1fc"),
            bg_color="transparent",
            command=self._on_nova_pressed
        )
        self.nova_button.place(relx=0.5, rely=0.55, anchor="center")

        self.app.bind("<Configure>", self.on_resize)

        # Response Label
        self.response_label = ctk.CTkLabel(
            self.app,
            text="",
            font=("Poppins", 14),
            text_color="#ffffff",
            wraplength=500,
            corner_radius=16,
            fg_color="#3a3a5c",
            anchor="w",
            justify="left",
            padx=12,
            pady=12
        )
        self.response_label.pack(pady=(0, 20))

        self.prompt_alpha = 0
        self.animate_prompt()

        self._is_speaking = False

    # ========== Glow =============
    def create_rectangle(self, canvas, x1, y1, x2, y2, radius=20, color="#9d7dff", width=5):
        canvas.create_rectangle(x1, y1, x2, y2, outline=color, width=width)

    def animate_glow(self):
        try:
            self.canvas.delete("all")
            cw = self.canvas.winfo_width()
            ch = self.canvas.winfo_height()
            cx, cy = cw / 2, ch / 2

            base_radius = 50
            rings = 3

            for i in range(rings):
                phase = (self.frame - i * 10) % 60
                pulsate = math.sin(math.radians(phase * 6)) * 30
                radius = base_radius + pulsate + i * 60
                color = self.glow_colors[i % len(self.glow_colors)]
                x1, y1 = cx - radius, cy - radius
                x2, y2 = cx + radius, cy + radius
                self.create_rectangle(self.canvas, x1, y1, x2, y2, color=color, width=3)

            self.frame += 1

        except Exception:
            pass

        self.app.after(40, self.animate_glow)

    # ========== Prompt Glow ==========
    def animate_prompt(self):
        self.prompt_alpha += 0.03
        alpha = (math.sin(self.prompt_alpha) + 1) / 2
        val = int(255 * alpha)
        try:
            self.prompt_label.configure(text_color=f"#{val:02x}{val:02x}{val:02x}")
        except:
            pass
        self.app.after(80, self.animate_prompt)

    # ========== Button ==========
    def _on_nova_pressed(self):
        if self.push_to_talk_callback:
            self.push_to_talk_callback()
        else:
            self.show()
            self.update_status("I'm listening...")
            if self.speak:
                self.speak("Yes, how can I help you?")

    # ========== Public API ==========
    def show(self):
        try:
            self.app.deiconify()
            self.app.lift()
            self.app.attributes("-topmost", True)
            self.app.focus_force()
        except:
            pass

    def hide(self):
        try:
            self.app.withdraw()
        except:
            pass

    def update_status(self, text):
        try:
            self.status_label.configure(text=text)
        except:
            pass

    def show_response(self, text):
        try:
            self.response_label.configure(text=text)
            if self.response_callback:
                self.response_callback(text)
            if self.speak:
                self._is_speaking = True
                self.speak(text)
                self.app.after(200, lambda: setattr(self, "_is_speaking", False))
        except Exception as e:
            print("Show response error:", e)

    def on_resize(self, event):
        self.nova_button.place(relx=0.5, rely=0.65, anchor="center")

    def run(self):
        self.app.mainloop()
