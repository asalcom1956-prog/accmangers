# ui/views/backup_view.py
import os
import shutil
import customtkinter as ctk
from tkinter import messagebox, filedialog
from datetime import datetime

class BackupView(ctk.CTkFrame):
    def __init__(self, master, go_back_callback, **kwargs):
        super().__init__(master, **kwargs)
        self.go_back_callback = go_back_callback
        
        # مسار قاعدة البيانات الأساسية
        self.db_name = "accounting_system.db"
        
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.setup_toolbar()
        self.setup_content()

    def setup_toolbar(self):
        toolbar = ctk.CTkFrame(self.container, height=50, fg_color=("gray85", "#2b2b2b"))
        toolbar.pack(fill="x", pady=(0, 20))
        
        btn_back = ctk.CTkButton(toolbar, text="🔙 رجوع للقائمة", width=100, command=self.go_back_callback, fg_color="#c0392b", hover_color="#922b21", text_color="white")
        btn_back.pack(side="left", padx=10, pady=10)
        
        ctk.CTkLabel(toolbar, text="النسخ الاحتياطي والاسترداد 💾", font=("Arial", 20, "bold"), text_color=("#f39c12", "#f1c40f")).pack(side="right", padx=20)

    def setup_content(self):
        content = ctk.CTkFrame(self.container, fg_color=("gray90", "#1e1e1e"), corner_radius=15)
        content.pack(fill="both", expand=True, padx=50, pady=20)
        
        ctk.CTkLabel(content, text="إدارة وأمان قاعدة البيانات", font=("Arial", 24, "bold"), text_color="#3498db").pack(pady=30)
        
        # زر إنشاء نسخة احتياطية يدوية
        btn_backup = ctk.CTkButton(content, text="📥 إنشاء نسخة احتياطية (حفظ في مسار خارجي)", font=("Arial", 18, "bold"), height=60, fg_color="#27ae60", hover_color="#1e8449", command=self.create_backup)
        btn_backup.pack(pady=20, padx=50, fill="x")
        
        # زر استرداد البيانات
        btn_restore = ctk.CTkButton(content, text="📤 استرداد نسخة سابقة (تحميل من ملف)", font=("Arial", 18, "bold"), height=60, fg_color="#e74c3c", hover_color="#c0392b", command=self.restore_backup)
        btn_restore.pack(pady=20, padx=50, fill="x")
        
        # ملاحظة تذكيرية
        note_text = ("ملاحظة هامة: \n"
                     "1. النظام يقوم تلقائياً بإنشاء نسخة صامتة في مجلد 'Backups' عند إغلاق البرنامج بشكل طبيعي.\n"
                     "2. عند استرداد أي نسخة، سيتم أخذ 'نسخة طوارئ' للبيانات الحالية لضمان عدم ضياع أي شيء بالغلط.")
        ctk.CTkLabel(content, text=note_text, font=("Arial", 14), text_color="gray", justify="right").pack(pady=40)

    def create_backup(self):
        if not os.path.exists(self.db_name):
            messagebox.showerror("خطأ", "قاعدة البيانات غير موجودة أو لم يتم إنشاؤها بعد!")
            return
            
        save_dir = filedialog.askdirectory(title="اختر مسار حفظ النسخة الاحتياطية (مثلاً: الفلاشة أو هارد خارجي)")
        if not save_dir:
            return # المستخدم ألغى العملية
            
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        backup_filename = f"ManualBackup_{timestamp}.db"
        dest_path = os.path.join(save_dir, backup_filename)
        
        try:
            shutil.copy2(self.db_name, dest_path)
            messagebox.showinfo("نجاح", f"تم حفظ النسخة الاحتياطية بنجاح!\n\nالمسار:\n{dest_path}")
        except Exception as e:
            messagebox.showerror("خطأ", f"حدث خطأ أثناء محاولة النسخ:\n{e}")

    def restore_backup(self):
        file_path = filedialog.askopenfilename(title="اختر ملف النسخة الاحتياطية (بصيغة .db)", filetypes=[("Database Files", "*.db")])
        if not file_path:
            return
            
        confirm = messagebox.askyesno("تحذير خطير ⚠️", 
                                      "هل أنت متأكد من استرداد هذه النسخة؟\n\n"
                                      "سيتم مسح البيانات الحالية واستبدالها بالنسخة التي اخترتها!\n"
                                      "(سيقوم البرنامج بأخذ نسخة طوارئ للبيانات الحالية قبل إتمام الاسترداد)")
        
        if confirm:
            try:
                # 1. إنشاء نسخة طوارئ للبيانات الحالية قبل مسحها
                if os.path.exists(self.db_name):
                    emergency_dir = "Backups"
                    if not os.path.exists(emergency_dir):
                        os.makedirs(emergency_dir)
                    timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
                    shutil.copy2(self.db_name, os.path.join(emergency_dir, f"Emergency_BeforeRestore_{timestamp}.db"))
                
                # 2. عملية الاسترداد الفعلية
                shutil.copy2(file_path, self.db_name)
                
                messagebox.showinfo("تم بنجاح", "تم استرداد قاعدة البيانات بنجاح!\nسيتم إغلاق البرنامج الآن لتطبيق التغييرات. يرجى إعادة تشغيله يدوياً.")
                
                # 3. إغلاق البرنامج الإجباري لتجنب تعارض قواعد البيانات
                os._exit(0)
            except Exception as e:
                messagebox.showerror("خطأ", f"حدث خطأ أثناء محاولة الاسترداد:\n{e}")