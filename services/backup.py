import sqlite3, tempfile, os, base64
from pathlib import Path
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from core.database import DATABASE_PATH

def backup(destination, password):
    if len(password)<12: raise ValueError('Use uma senha de pelo menos 12 caracteres.')
    salt=os.urandom(16)
    key=base64.urlsafe_b64encode(Scrypt(salt=salt,length=32,n=2**15,r=8,p=1).derive(password.encode()))
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'backup.db'
        with sqlite3.connect(str(DATABASE_PATH)) as src, sqlite3.connect(str(path)) as dst:
            src.backup(dst)
        data=b'KTBACKUP1'+salt+Fernet(key).encrypt(path.read_bytes())
        with open(destination,'xb') as out: out.write(data)

def decrypt_backup(source,destination,password):
    data=Path(source).read_bytes()
    if not data.startswith(b'KTBACKUP1'): raise ValueError('Formato inválido.')
    key=base64.urlsafe_b64encode(Scrypt(salt=data[9:25],length=32,n=2**15,r=8,p=1).derive(password.encode()))
    raw=Fernet(key).decrypt(data[25:])
    with open(destination,'xb') as out: out.write(raw)
