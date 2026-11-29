from sqlmodel import Field, SQLModel


class UsuarioBase(SQLModel):
    email: str = Field(unique=True, index=True)
    nombre: str


class Usuario(UsuarioBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    password_hash: str


class UsuarioCreate(UsuarioBase):
    password: str


class UsuarioPublic(UsuarioBase):
    id: int


class LoginRequest(SQLModel):
    email: str
    password: str


class LinkBase(SQLModel):
    url_original: str


class Link(LinkBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    codigo_corto: str = Field(unique=True, index=True)
    clics: int = Field(default=0)
    usuario_id: int = Field(foreign_key="usuario.id")


class LinkCreate(LinkBase):
    pass


class LinkPublic(LinkBase):
    id: int
    codigo_corto: str
    clics: int
