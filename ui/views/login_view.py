# ui/views/login_view.py
import customtkinter as ctk
from tkinter import messagebox

class LoginView(ctk.CTkFrame):
    def __init__(self, master, on_login_success, settings, save_settings_callback, **kwargs):
        super().__init__(master, **kwargs)
        self.on_login_success = on_login_success
        self.settings = settings
        self.save_callback = save_settings_callback

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.login_box = ctk.CTkFrame(self, width=400, corner_radius=15, fg_color=("#FFFFFF", "#2C3E50"))
        self.login_box.grid(row=0, column=0, padx=20, pady=20)
        
        self.title_label = ctk.CTkLabel(self.login_box, text="تسجيل الدخول", font=("Arial", 28, "bold"))
        self.title_label.pack(pady=(30, 10), padx=50)

        # حقل اسم المستخدم
        self.username_entry = ctk.CTkEntry(self.login_box, placeholder_text="اسم المستخدم (admin)", font=("Arial", 16), height=45)
        self.username_entry.pack(pady=10, fill="x", padx=40)

        # حقل كلمة المرور
        self.password_entry = ctk.CTkEntry(self.login_box, placeholder_text="كلمة المرور (admin)", font=("Arial", 16), height=45, show="*")
        self.password_entry.pack(pady=10, fill="x", padx=40)

        # زر تذكرني (Checkbox)
        self.remember_var = ctk.BooleanVar(value=self.settings.get("remember_me", False))
        self.remember_check = ctk.CTkCheckBox(self.login_box, text="تذكر بياناتي", variable=self.remember_var, font=("Arial", 14))
        self.remember_check.pack(pady=5, padx=40, anchor="e")

        # تعبئة البيانات تلقائياً إذا كانت محفوظة
        if self.remember_var.get():
            self.username_entry.insert(0, self.settings.get("saved_user", ""))
            self.password_entry.insert(0, self.settings.get("saved_pass", ""))

        self.login_button = ctk.CTkButton(self.login_box, text="دخول", font=("Arial", 18, "bold"), height=50, command=self.check_login)
        self.login_button.pack(pady=(20, 30), fill="x", padx=40)

        self.master.bind('<Return>', lambda event: self.check_login())

    def check_login(self):
        u = self.username_entry.get().strip().lower()
        p = self.password_entry.get().strip().lower()

        if (u == "admin" and p == "admin") or (u == "ادمن" and p == "ادمن"):
            # إذا مأشر على "تذكرني"، نحفظ البيانات
            if self.remember_var.get():
                self.settings["remember_me"] = True
                self.settings["saved_user"] = u
                self.settings["saved_pass"] = p
            else:
                # إذا شال التأشير، نمسح البيانات المحفوظة
                self.settings["remember_me"] = False
                self.settings["saved_user"] = ""
                self.settings["saved_pass"] = ""
            
            # حفظ التغييرات في ملف settings.json
            self.save_callback(self.settings)
            
            self.master.unbind('<Return>')
            self.on_login_success()
        else:
            messagebox.showerror("خطأ", "بيانات الدخول غير صحيحة!")