import os
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles

# Cargar variables de entorno desde .env si existe
load_dotenv()

from database.db import init_db
from routers import (
    math_router,
    calculus_router,
    algebra_router,
    auth_router,
    history_router,
    learning_router,
    ai_router,
)

# Inicializar tablas de la base de datos al arrancar
init_db()

STATIC_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "static"))

app = FastAPI(
    title="MathGloop API - Motor Inteligente de Resolución Matemática y Gemini AI",
    description="API REST modular y autónoma para la resolución paso a paso de problemas de Cálculo y Álgebra con integración de Gemini (gemini-2.5-flash), auto-aprendizaje, auto-reparación de sintaxis, autenticación JWT e historial.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configuración de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Servir archivos estáticos si existen
if os.path.exists(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# Registrar Routers
app.include_router(auth_router)
app.include_router(history_router)
app.include_router(learning_router)
app.include_router(ai_router)
app.include_router(math_router)
app.include_router(calculus_router)
app.include_router(algebra_router)


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    return JSONResponse(
        status_code=400,
        content={"success": False, "error": str(exc), "type": "ValueError"}
    )


CACHE_HEADERS = {
    "Cache-Control": "no-cache, no-store, must-revalidate, max-age=0",
    "Pragma": "no-cache",
    "Expires": "0"
}


@app.get("/", tags=["Web"])
async def serve_home():
    """Sirve el portal de acceso y conexión de MathGloop."""
    index_file = os.path.join(STATIC_DIR, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file, headers=CACHE_HEADERS)
    return {
        "api": "MathGloop API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/login", tags=["Web"])
async def serve_login():
    """Ruta directa para la pantalla de inicio de sesión."""
    index_file = os.path.join(STATIC_DIR, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file, headers=CACHE_HEADERS)
    return {"message": "Interfaz web no disponible"}


@app.get("/register", tags=["Web"])
async def serve_register():
    """Ruta directa para la pantalla de registro."""
    index_file = os.path.join(STATIC_DIR, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file, headers=CACHE_HEADERS)
    return {"message": "Interfaz web no disponible"}


@app.get("/health", tags=["General"])
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run("main:app", host=host, port=port, reload=False)