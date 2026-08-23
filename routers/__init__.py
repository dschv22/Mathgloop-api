from .math_router import router as math_router
from .calculus_router import router as calculus_router
from .algebra_router import router as algebra_router
from .auth_router import router as auth_router
from .history_router import router as history_router
from .learning_router import router as learning_router
from .ai_router import router as ai_router

__all__ = [
    "math_router",
    "calculus_router",
    "algebra_router",
    "auth_router",
    "history_router",
    "learning_router",
    "ai_router",
]
