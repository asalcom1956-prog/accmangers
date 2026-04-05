# ui/views/login_view.py
import customtkinter as ctk
from database.models import verify_login

class LoginView(ctk.CTkFrame):
    def __init__(self, master, on_login_success, **kwargs):
        super().__init__(master, **kwargs)
        self.on_login_success = on_login_success

        # الإطار المركزي اللي راح يكون بنص الشاشة
        self.center_frame = ctk.CTkFrame(self, width=450, height=500, corner_radius=20, fg_color=("#ffffff", "#212F3D"))
        self.center_frame.place(relx=0.5, rely=0.5, anchor="center")
        self.center_frame.pack_propagate(False) # حتى يحافظ على حجمه

        # أيقونة أو عنوان
        ctk.CTkLabel(self.center_frame, text="🔒", font=("Arial", 60)).pack(pady=(40, 10))
        ctk.CTkLabel(self.center_frame, text="نظام الإدارة الاحترافي", font=("Arial", 24, "bold"), text_color=("#2C3E50", "#ECF0F1")).pack(pady=(0, 30))

        # حقول الإدخال
        self.entry_user = ctk.CTkEntry(self.center_frame, width=300, height=45, placeholder_text="اسم المستخدم", font=("Arial", 16), justify="center")
        self.entry_user.pack(pady=10)

        self.entry_pass = ctk.CTkEntry(self.center_frame, width=300, height=45, placeholder_text="كلمة المرور", show="*", font=("Arial", 16), justify="center")
        self.entry_pass.pack(pady=10)

        # رسالة الخطأ (مخفية بالبداية)
        self.lbl_error = ctk.CTkLabel(self.center_frame, text="", font=("Arial", 14), text_color="#E74C3C")
        self.lbl_error.pack(pady=5)

        # زر الدخول
        self.btn_login = ctk.CTkButton(self.center_frame, text="تسجيل الدخول", font=("Arial", 18, "bold"), height=50, width=300, 
                                       fg_color=("#3498DB", "#1F6AA5"), hover_color=("#2980B9", "#144870"), text_color="white", command=self.attempt_login)
        self.btn_login.pack(pady=20)

        # ربط زر الـ Enter بالكيبورد بدالة الدخول
        self.entry_pass.bind("<Return>", lambda e: self.attempt_login())
        self.entry_user.bind("<Return>", lambda e: self.attempt_login())

    def attempt_login(self):
        user = self.entry_user.get()
        password = self.entry_pass.get()

        if not user or not password:
            self.lbl_error.configure(text="❌ يرجى إدخال اسم المستخدم وكلمة المرور")
            return

        is_valid, user_data = verify_login(user, password)
        
        if is_valid:
            self.lbl_error.configure(text="✅ تم الدخول بنجاح!", text_color="#27ae60")
            # استدعاء دالة بناء البرنامج اللي بملف main.py
            self.after(500, self.on_login_success) 
        else:
            self.lbl_error.configure(text="❌ بيانات الدخول غير صحيحة", text_color="#E74C3C")