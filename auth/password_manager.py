# auth/password_manager.py
import hashlib

def hash_password(password: str) -> str:
    """تشفير كلمة المرور للحماية"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(stored_password: str, provided_password: str) -> bool:
    """التحقق من تطابق كلمة المرور"""
    return stored_password == hash_password(provided_password)