# ui/themes.py
import customtkinter as ctk

def apply_default_theme():
    # إعدادات المظهر الأساسية
    ctk.set_appearance_mode("dark")  # أو "light"
    ctk.set_default_color_theme("blue")


# إعدادات الخطوط للمشروع
APP_FONT = ("Cairo", 14, "bold") # خط حديث يدعم العربية
TITLE_FONT = ("Cairo", 24, "bold")