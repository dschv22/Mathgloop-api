# 🚀 MathGloop API
> **API REST Inteligente y Modular de Resolución Matemática (Cálculo y Álgebra)** con motor de reglas pedagógicas, reconocimiento de patrones, generación de transcripción para cuaderno de apuntes, **clasificación automática de problemas**, **historial persistente de consultas por usuario** y **autenticación segura con JWT**.

---

## 🛠️ Tecnologías Utilizadas

| Categoría | Tecnología / Librería | Propósito |
| :--- | :--- | :--- |
| **Framework Web** | [FastAPI](https://fastapi.tiangolo.com/) | API REST asíncrona de alto rendimiento y documentación automática (Swagger/OpenAPI). |
| **Servidor ASGI** | [Uvicorn](https://www.uvicorn.org/) | Servidor web asíncrono ultrarrápido para Python. |
| **Cómputo Simbólico** | [SymPy](https://www.sympy.org/) | Álgebra computacional simbólica, derivación, integración, límites y fórmulas LaTeX. |
| **Base de Datos** | [SQLite3](https://www.sqlite.org/) | Base de datos relacional ligera y persistente sin dependencias externas (`database/mathgloop.db`). |
| **Seguridad y Cifrado** | [Bcrypt](https://pypi.org/project/bcrypt/) | Hashing seguro de contraseñas con salting adaptativo. |
| **Autenticación** | [Python-Jose (JWT)](https://python-jose.readthedocs.io/) | Emisión y validación de tokens de acceso JSON Web Tokens con caducidad. |
| **Validación de Datos** | [Pydantic v2](https://docs.pydantic.dev/) | Tipado estricto, esquemas DTO y validación automática de solicitudes. |
| **Testing** | [HTTPX](https://www.python-httpx.org/) + `TestClient` | Suite de pruebas automatizadas para validar rutas, autenticación y cómputo matemático. |

---

## 📂 Estructura del Proyecto (Arquitectura Limpia y Escalable)

```
Mathgloop-api/
│
├── main.py                     # Punto de entrada FastAPI, configuración de CORS, inicio de DB y registro de routers
├── requirements.txt            # Dependencias del proyecto
├── README.md                   # Documentación completa del proyecto
│
├── database/                   # Capa de Acceso a Datos (Persistencia)
│   ├── __init__.py
│   ├── db.py                   # Conexión SQLite, esquemas de tablas (users, history) y operaciones CRUD
│   └── mathgloop.db            # Archivo de base de datos SQLite persistente
│
├── models/                     # Esquemas de Datos y DTOs (Pydantic)
│   ├── __init__.py
│   ├── auth_models.py          # DTOs de Registro, Login, JWT Tokens y Usuario
│   ├── history_models.py       # DTOs de Historial de consultas, Estadísticas y Clasificación
│   └── math_models.py          # DTOs de Problemas matemáticos, Pasos detallados y Respuestas
│
├── services/                   # Lógica de Negocio y Motor de Reglas (Patrón Strategy)
│   ├── __init__.py
│   ├── auth_service.py         # Cifrado con Bcrypt, creación/validación de JWT y middleware get_current_user
│   ├── base_solver.py          # Clase base con parseo matemático inteligente y generador de formato para libreta
│   ├── classifier.py           # Motor inteligente de Clasificación Automática de Problemas (Cálculo vs Álgebra)
│   ├── eval_solver.py          # Evaluador de funciones f(x) y pendientes f'(x) en puntos específicos
│   ├── rule_engine.py          # Despachador central de reglas y preguntas en lenguaje natural
│   │
│   ├── calculus/               # Módulos de Resolución para Cálculo
│   │   ├── __init__.py
│   │   ├── derivative_solver.py# Derivadas de orden n, potencia, cadena, producto, cociente y evaluación en punto
│   │   ├── integral_solver.py  # Integrales indefinidas (+C) y definidas (Teorema Fundamental del Cálculo)
│   │   └── limit_solver.py     # Límites directos, formas 0/0, cancelación algebraica y Regla de L'Hôpital
│   │
│   └── algebra/                # Módulos de Resolución para Álgebra
│       ├── __init__.py
│       ├── equation_solver.py  # Ecuaciones lineales y cuadráticas (discriminante Δ y fórmula general de Bhaskara)
│       ├── factor_solver.py    # Diferencia de cuadrados, trinomios cuadráticos y factor común
│       └── simplify_solver.py  # Expansión de polinomios y simplificación racional
│
├── routers/                    # Controladores y Endpoints de la API REST
│   ├── __init__.py
│   ├── auth_router.py          # /api/v1/auth/register, /login, /token, /me
│   ├── history_router.py       # /api/v1/history, /history/stats, /classify
│   ├── math_router.py          # /api/v1/solve, /pregunta, /rules
│   ├── calculus_router.py      # /api/v1/calculus/derivative, /integral, /limit (Protegidos con JWT)
│   └── algebra_router.py       # /api/v1/algebra/equation, /simplify, /expand, /factor (Protegidos con JWT)
│
└── tests/                      # Suite de Pruebas Automatizadas
    └── test_math_api.py        # Pruebas integrales de Auth, Cálculo, Álgebra, Clasificador e Historial
```

---

## 🌟 Características Destacadas

### 1. 🔐 Autenticación de Usuarios (JWT + SQLite)
- **Registro (`POST /api/v1/auth/register`)**: Crea una cuenta en la tabla `users` con contraseña encriptada con `bcrypt`.
- **Login (`POST /api/v1/auth/login`)**: Devuelve un `access_token` JWT para autenticar todas las peticiones posteriores.
- **Doble soporte de envío de token**:
  - En cabeceras HTTP: `Authorization: Bearer <TOKEN>`
  - En parámetros URL: `?token=<TOKEN>` (ideal para pruebas directas en el navegador).

## 🧠 Características Principales

- **🤖 Motor Autónomo de Auto-Aprendizaje y Auto-Completado**:
  - Memoriza patrones estructurales en SQLite (`learned_patterns`) y refuerza su nivel de confianza con cada cálculo.
  - Auto-repara expresiones con sintaxis incompleta, paréntesis desbalanceados y multiplica implícitamente (`3(x+1` $\rightarrow$ `3*(x+1)`).
  - Traduce funciones matemáticas en lenguaje natural/español (`sen(2x)` $\rightarrow$ `sin(2*x)`, `raiz(x)` $\rightarrow$ `sqrt(x)`, `ln` $\rightarrow$ `log`).
  - Endpoints para consultar métricas de aprendizaje y enseñar nuevos atajos: `/api/v1/learning/stats`, `/api/v1/learning/patterns`, `/api/v1/learning/teach`.
- **🎯 Clasificación Automática de Problemas (`/api/v1/classify`)**:
  - Análisis inteligente de expresiones para sugerir categoría, operación y nivel de confianza.
- **📚 Formato Especial para Cuaderno (`notebook_format`)**:
  - Salida estructurada lista para transcribir con recuadros de respuesta final y justificaciones teóricas.
- **🔒 Autenticación Segura (JWT + Cookies + URL Query)**:
  - Tokens persistentes para Web y WebView de Android.
- **📊 Historial de Consultas Persistente**:
  - Cada usuario mantiene su registro histórico y estadísticas de uso.

### 3. 🧠 Clasificación Automática de Problemas
- **Endpoint (`POST /api/v1/classify` o `GET /api/v1/classify?q=...`)**:
- Detecta automáticamente si una expresión matemática corresponde a **Cálculo** o **Álgebra**, la operación recomendada (derivada, integral, límite, ecuación, etc.), su nivel de confianza (0.0 a 1.0) y la justificación teórica.

### 4. 📝 Transcripción para el Cuaderno (`notebook_format`)
Cada respuesta incluye el campo `notebook_format` con la transcripción exacta y ordenada paso a paso lista para copiar en tu libreta:
- Identificación del patrón matemático.
- Justificación teórica de cada paso.
- Ecuación intermedia a anotar.
- Respuesta final recuadrada.

### 5. 🌐 Consultas en Lenguaje Natural (`/api/v1/pregunta`)
Entiende formatos libres como:
- `f(x) = 2x, x=2` (calcula $f(2) = 4$ y $f'(2) = 2$).
- `derivar 3*x^2 + 5*x`
- `x^2 - 5*x + 6 = 0`

---

## ⚙️ Guía de Instalación y Uso

### 1. Clonar y activar el entorno virtual
En Windows (PowerShell):
```powershell

.venv\Scripts\Activate.ps1

```

### 2. Iniciar el servidor
```powershell
uvicorn main:app --reload
```

### 3. Acceder a la documentación interactiva
- **Swagger UI**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

---

## 🚀 Ejemplos de Uso

### Paso 1: Registrar un usuario
```bash
curl -X POST "http://127.0.0.1:8000/api/v1/auth/register" \
     -H "Content-Type: application/json" \
     -d '{
       "username": "estudiante2026",
       "email": "estudiante@mathgloop.com",
       "password": "mi_password_seguro_123"
     }'
```
*Respuesta:*
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "username": "estudiante2026"
}
```

### Paso 2: Resolver un ejercicio matemático (con Token)

#### En el navegador:
```
http://127.0.0.1:8000/api/v1/pregunta?f(x)=2x, x=2&token=TU_TOKEN_AQUI
```
```
http://127.0.0.1:8000/api/v1/calculus/derivative?expr=3*x^2+5*x-4&token=TU_TOKEN_AQUI
```
```
http://127.0.0.1:8000/api/v1/algebra/equation?expr=x^2-5*x+6=0&token=TU_TOKEN_AQUI
```

#### En cURL (Header):
```bash
curl -X POST "http://127.0.0.1:8000/api/v1/calculus/derivative" \
     -H "Authorization: Bearer TU_TOKEN_AQUI" \
     -H "Content-Type: application/json" \
     -d '{"expression": "sin(2*x)", "variable": "x"}'
```

### Paso 3: Consultar tu historial y estadísticas
```bash
curl -X GET "http://127.0.0.1:8000/api/v1/history" \
     -H "Authorization: Bearer TU_TOKEN_AQUI"
```
```bash
curl -X GET "http://127.0.0.1:8000/api/v1/history/stats" \
     -H "Authorization: Bearer TU_TOKEN_AQUI"
```

---

## 🧪 Pruebas Automatizadas

Para validar todos los módulos (Auth, DB, Cálculo, Álgebra, Clasificador e Historial):
```powershell
python tests/test_math_api.py
```

Requerimientos:
```powershell
pip install -r requirements.txt
```