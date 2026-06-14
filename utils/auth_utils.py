import sys
import os
import bcrypt
from sqlalchemy import Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base

caminho_raiz = os.path.abspath(os.path.join(os.path.dirname(__file__), '../'))
if caminho_raiz not in sys.path:
    sys.path.append(caminho_raiz)

from database.db import engine, SessionLocal

Base = declarative_base()

class Usuario(Base):
    __tablename__ = "usuarios"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    nicho = Column(String, nullable=True)

def inicializar_banco():
    Base.metadata.create_all(bind=engine)

def cadastrar_usuario(username, password):
    inicializar_banco()
    db = SessionLocal()
    try:
        username_limpo = username.strip()
        existe = db.query(Usuario).filter(Usuario.username == username_limpo).first()
        if existe:
            return False, "Este nome de usuário já está em uso."
        
        password_bytes = password.encode('utf-8')
        salt = bcrypt.gensalt()
        password_hash = bcrypt.hashpw(password_bytes, salt).decode('utf-8')
        
        novo_usuario = Usuario(username=username_limpo, password_hash=password_hash, nicho=None)
        db.add(novo_usuario)
        db.commit()
        return True, "Conta criada com sucesso. Efetue o login."
    except Exception as e:
        return False, f"Erro ao registrar: {str(e)}"
    finally:
        db.close()

def autenticar_usuario(username, password):
    inicializar_banco()
    db = SessionLocal()
    try:
        username_limpo = username.strip()
        usuario = db.query(Usuario).filter(Usuario.username == username_limpo).first()
        if not usuario:
            return None
        
        password_bytes = password.encode('utf-8')
        hash_bytes = usuario.password_hash.encode('utf-8')
        
        if bcrypt.checkpw(password_bytes, hash_bytes):
            return {"username": usuario.username, "nicho": usuario.nicho}
        return None
    except Exception:
        return None
    finally:
        db.close()

def salvar_nicho_do_usuario(username, nicho_nome):
    db = SessionLocal()
    try:
        usuario = db.query(Usuario).filter(Usuario.username == username).first()
        if usuario:
            usuario.nicho = nicho_nome
            db.commit()
            return True
        return False
    except:
        return False
    finally:
        db.close()