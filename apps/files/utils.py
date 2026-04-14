from cryptography.fernet import Fernet
def generate_key(): return Fernet.generate_key()
def encrypt_file(d,k): return Fernet(k).encrypt(d)
def decrypt_file(d,k): return Fernet(k).decrypt(d)
