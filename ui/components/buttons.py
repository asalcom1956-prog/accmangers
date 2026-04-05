# ui/components/buttons.py
import customtkinter as ctk
from ui.themes import APP_FONT

class PrimaryButton(ctk.CTkButton):
    def __init__(self, master, text, command, **kwargs):
        super().__init__(
            master=master,
            text=text,
            command=command,
            font=APP_FONT,
            corner_radius=8,
            height=40,
            **kwargs
        )