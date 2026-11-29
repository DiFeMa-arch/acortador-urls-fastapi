import secrets
import string
from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from sqlmodel import Session, select

from database import crear_tablas, get_session
from models import (
    Link,
    LinkCreate,
    LinkPublic,
    LoginRequest,
    Usuario,
    UsuarioCreate,
    UsuarioPublic,
)
from security import (
    crear_access_token,
    obtener_usuario_actual,
    password_hash,
)

app = FastAPI(
    title="Acortador de URLs Pro",
    description="API REST para acortar enlaces con analíticas de clics y seguridad JWT.",
    version="1.0.0",
)


@app.on_event("startup")
def on_startup():
    crear_tablas()


def generar_codigo(largo: int = 6) -> str:
    caracteres = string.ascii_letters + string.digits
    return "".join(secrets.choice(caracteres) for _ in range(largo))


@app.post("/usuarios", response_model=UsuarioPublic, status_code=201, tags=["Autenticación"])
def registrar_usuario(entrada: UsuarioCreate, session: Session = Depends(get_session)):
    existente = session.exec(select(Usuario).where(Usuario.email == entrada.email)).first()
    if existente:
        raise HTTPException(status_code=400, detail="El email ya está registrado")
    db_usuario = Usuario(
        email=entrada.email,
        nombre=entrada.nombre,
        password_hash=password_hash.hash(entrada.password),
    )
    session.add(db_usuario)
    session.commit()
    session.refresh(db_usuario)
    return db_usuario


@app.post("/login", tags=["Autenticación"])
def login(entrada: LoginRequest, session: Session = Depends(get_session)):
    usuario = session.exec(select(Usuario).where(Usuario.email == entrada.email)).first()
    if not usuario or not password_hash.verify(entrada.password, usuario.password_hash):
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")
    token = crear_access_token({"sub": str(usuario.id), "email": usuario.email})
    return {"access_token": token, "token_type": "bearer"}


@app.post("/acortar", response_model=LinkPublic, status_code=201, tags=["Links"])
def cargar_url(
    entrada: LinkCreate,
    usuario_actual: Usuario = Depends(obtener_usuario_actual),
    session: Session = Depends(get_session),
):
    codigo = generar_codigo()
    db_link = Link(
        url_original=entrada.url_original,
        codigo_corto=codigo,
        usuario_id=usuario_actual.id,
    )
    session.add(db_link)
    session.commit()
    session.refresh(db_link)
    return db_link


@app.get("/mis-links", response_model=list[LinkPublic], tags=["Links"])
def listar_link(
    usuario_actual: Usuario = Depends(obtener_usuario_actual),
    session: Session = Depends(get_session),
):
    return session.exec(select(Link).where(Link.usuario_id == usuario_actual.id)).all()


@app.delete("/mis-links/{link_id}", tags=["Links"])
def borrar_link(
    link_id: int,
    usuario_actual: Usuario = Depends(obtener_usuario_actual),
    session: Session = Depends(get_session),
):
    link = session.get(Link, link_id)
    if not link or link.usuario_id != usuario_actual.id:
        raise HTTPException(status_code=404, detail="Link no encontrado")
    session.delete(link)
    session.commit()
    return {"mensaje": "Link eliminado"}


@app.get("/health", tags=["Sistema"])
def obtener_health():
    return {"status": "ok"}


# La ruta dinámica /{codigo} debe ir al final para no interceptar rutas fijas como /health o /mis-links.
@app.get("/{codigo}", tags=["Redireccion"])
def obtener_redireccion(codigo: str, session: Session = Depends(get_session)):
    link = session.exec(select(Link).where(Link.codigo_corto == codigo)).first()
    if not link:
        raise HTTPException(status_code=404, detail="Link no encontrado")
    link.clics += 1
    session.add(link)
    session.commit()
    return RedirectResponse(url=link.url_original)
