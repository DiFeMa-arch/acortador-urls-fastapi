# Acortador de URLs Pro (API REST)

API REST profesional para acortar enlaces largos, redirigir con conteo de clics en tiempo real y gestionar analíticas privadas por usuario mediante autenticación JWT.

## Características principales

* **Autenticación y Seguridad:** Registro con hashing Argon2id (`pwdlib`) y login *stateless* con Tokens JWT (`PyJWT`).
* **Acortamiento y Redirección:** Generación de códigos cortos únicos de 6 caracteres (`secrets`) y redirección HTTP (`307`) con incremento automático de clics.
* **Analíticas Privadas (Ownership):** Cada usuario autenticado consulta y elimina únicamente sus propios enlaces (`GET /mis-links`, `DELETE /mis-links/{link_id}`).
* **Documentación Interactiva:** Swagger UI agrupado por categorías (`/docs`) y *Healthcheck* listo para despliegue en la nube (`GET /health`).

## Stack Tecnológico

* **Lenguaje:** Python 3.14
* **Framework Web:** FastAPI + Uvicorn
* **ORM y Base de Datos:** SQLModel + SQLite
* **Seguridad:** `pwdlib[argon2]`, `PyJWT`, `pydantic-settings`

## Estructura del Proyecto

```text
acortador_urls/
├── main.py          # Rutas de la API, redirección y documentación Swagger
├── models.py        # Modelos SQLModel y esquemas DTO (Create / Table / Public)
├── security.py      # Hashing Argon2id, generación y validación de JWT
├── database.py      # Conexión SQLite y sesiones por petición
├── requirements.txt # Dependencias del proyecto
└── .env.example     # Plantilla de variables de entorno
```

## Cómo ejecutarlo en local

1. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```
2. Copiar `.env.example` a `.env` y definir una `SECRET_KEY`.
3. Iniciar el servidor:
   ```bash
   python -m uvicorn main:app --reload --port 8092
   ```
4. Abrir Swagger en el navegador: `http://127.0.0.1:8092/docs`
