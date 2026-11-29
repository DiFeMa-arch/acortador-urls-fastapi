from sqlmodel import Session, SQLModel, create_engine

DATABASE_URL = "sqlite:///acortador.db"
engine = create_engine(DATABASE_URL)


def crear_tablas():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session
