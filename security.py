from datetime import datetime, timedelta, timezone
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pwdlib import PasswordHash
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlmodel import Session

from database import get_session
from models import Usuario


class Settings(BaseSettings):
    secret_key: str = "clave_respaldo_acortador_2026"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
ALGORITHM = "HS256"
password_hash = PasswordHash.recommended()
security = HTTPBearer()


def crear_access_token(data: dict, minutos: int = 60) -> str:
    copia = data.copy()
    copia["exp"] = datetime.now(timezone.utc) + timedelta(minutes=minutos)
    return jwt.encode(copia, settings.secret_key, algorithm=ALGORITHM)


def obtener_usuario_actual(
    credenciales: HTTPAuthorizationCredentials = Depends(security),
    session: Session = Depends(get_session),
) -> Usuario:
    token = credenciales.credentials
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM])
        usuario_id = payload.get("sub")
        if usuario_id is None:
            raise HTTPException(status_code=401, detail="Token inválido")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Token inválido o expirado")

    usuario = session.get(Usuario, int(usuario_id))
    if not usuario:
        raise HTTPException(status_code=401, detail="Usuario no encontrado")
    return usuario
