import sqlite3
import os
from datetime import datetime
from typing import Optional, Dict, Any, List

DB_PATH = os.getenv(
    "DATABASE_PATH",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "mathgloop.db"))
)


def get_db_connection() -> sqlite3.Connection:
    # Asegurar que el directorio padre exista en cualquier entorno de hosting
    db_dir = os.path.dirname(os.path.abspath(DB_PATH))
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Inicializa las tablas de usuarios y de historial si no existen."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Tabla de Usuarios
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            hashed_password TEXT NOT NULL,
            created_at TEXT NOT NULL,
            is_active INTEGER DEFAULT 1
        )
    """)

    # Tabla de Historial de Consultas
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            expression TEXT NOT NULL,
            category TEXT NOT NULL,
            operation TEXT NOT NULL,
            result TEXT NOT NULL,
            result_latex TEXT,
            pattern_detected TEXT,
            execution_time_ms REAL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    # Tabla de Memoria de Aprendizaje Autónomo (Patrones y Reglas Auto-aprendidas)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS learned_patterns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pattern_signature TEXT UNIQUE NOT NULL,
            category TEXT NOT NULL,
            operation TEXT NOT NULL,
            transformation_rule TEXT,
            notebook_template TEXT,
            times_used INTEGER DEFAULT 1,
            confidence_score REAL DEFAULT 0.95,
            learned_from TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)

    # Índices para consultas eficientes
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_history_user_id ON history(user_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_history_created_at ON history(created_at)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_learned_signature ON learned_patterns(pattern_signature)")
    
    conn.commit()
    conn.close()


# -------------------------------------------------------------
# Operaciones de Usuarios
# -------------------------------------------------------------

def create_user(username: str, email: str, hashed_password: str) -> Dict[str, Any]:
    """Registra un nuevo usuario en la base de datos."""
    conn = get_db_connection()
    cursor = conn.cursor()
    created_at = datetime.utcnow().isoformat()
    try:
        cursor.execute("""
            INSERT INTO users (username, email, hashed_password, created_at, is_active)
            VALUES (?, ?, ?, ?, 1)
        """, (username.strip(), email.strip().lower(), hashed_password, created_at))
        conn.commit()
        user_id = cursor.lastrowid
        return {
            "id": user_id,
            "username": username.strip(),
            "email": email.strip().lower(),
            "created_at": created_at,
            "is_active": True
        }
    finally:
        conn.close()


def get_user_by_username_or_email(identifier: str) -> Optional[Dict[str, Any]]:
    """Busca un usuario por username o email."""
    conn = get_db_connection()
    cursor = conn.cursor()
    clean_id = identifier.strip().lower()
    cursor.execute("""
        SELECT id, username, email, hashed_password, created_at, is_active
        FROM users
        WHERE LOWER(username) = ? OR LOWER(email) = ?
    """, (clean_id, clean_id))
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None


def get_user_by_id(user_id: int) -> Optional[Dict[str, Any]]:
    """Busca un usuario por su ID."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, username, email, created_at, is_active
        FROM users
        WHERE id = ?
    """, (user_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None


# -------------------------------------------------------------
# Operaciones de Historial de Consultas
# -------------------------------------------------------------

def save_query_history(
    user_id: int,
    expression: str,
    category: str,
    operation: str,
    result: str,
    result_latex: Optional[str] = None,
    pattern_detected: Optional[str] = None,
    execution_time_ms: Optional[float] = None
) -> int:
    """Registra una consulta resuelta en el historial del usuario."""
    conn = get_db_connection()
    cursor = conn.cursor()
    created_at = datetime.utcnow().isoformat()
    try:
        cursor.execute("""
            INSERT INTO history (
                user_id, expression, category, operation,
                result, result_latex, pattern_detected,
                execution_time_ms, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            expression,
            category,
            operation,
            str(result),
            result_latex,
            pattern_detected,
            execution_time_ms,
            created_at
        ))
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def get_user_history(
    user_id: int,
    limit: int = 20,
    offset: int = 0,
    category: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Obtiene el historial paginado de cálculos del usuario."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if category and category != "all":
        cursor.execute("""
            SELECT id, user_id, expression, category, operation,
                   result, result_latex, pattern_detected,
                   execution_time_ms, created_at
            FROM history
            WHERE user_id = ? AND category = ?
            ORDER BY id DESC
            LIMIT ? OFFSET ?
        """, (user_id, category.lower(), limit, offset))
    else:
        cursor.execute("""
            SELECT id, user_id, expression, category, operation,
                   result, result_latex, pattern_detected,
                   execution_time_ms, created_at
            FROM history
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT ? OFFSET ?
        """, (user_id, limit, offset))

    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_history_by_id(history_id: int, user_id: int) -> Optional[Dict[str, Any]]:
    """Obtiene un registro específico de historial de un usuario."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, user_id, expression, category, operation,
               result, result_latex, pattern_detected,
               execution_time_ms, created_at
        FROM history
        WHERE id = ? AND user_id = ?
    """, (history_id, user_id))
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None


def clear_user_history(user_id: int) -> int:
    """Borra todo el historial de un usuario y devuelve el número de registros eliminados."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM history WHERE user_id = ?", (user_id,))
    deleted_count = cursor.rowcount
    conn.commit()
    conn.close()
    return deleted_count


def get_user_stats(user_id: int) -> Dict[str, Any]:
    """Calcula estadísticas del usuario: total resueltos, por categoría y tiempo promedio."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Total de consultas
    cursor.execute("SELECT COUNT(*) as total, AVG(execution_time_ms) as avg_time FROM history WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    total = row["total"] if row else 0
    avg_time = round(row["avg_time"] or 0.0, 2) if row else 0.0

    # Desglose por categoría
    cursor.execute("""
        SELECT category, COUNT(*) as count
        FROM history
        WHERE user_id = ?
        GROUP BY category
    """, (user_id,))
    cat_rows = cursor.fetchall()
    by_category = {r["category"]: r["count"] for r in cat_rows}

    # Desglose por operación
    cursor.execute("""
        SELECT operation, COUNT(*) as count
        FROM history
        WHERE user_id = ?
        GROUP BY operation
    """, (user_id,))
    op_rows = cursor.fetchall()
    by_operation = {r["operation"]: r["count"] for r in op_rows}

    conn.close()

    return {
        "user_id": user_id,
        "total_queries": total,
        "average_execution_time_ms": avg_time,
        "queries_by_category": by_category,
        "queries_by_operation": by_operation
    }


# -------------------------------------------------------------
# Operaciones de Auto-Aprendizaje (Self-Learning Memory)
# -------------------------------------------------------------

def save_or_update_learned_pattern(
    pattern_signature: str,
    category: str,
    operation: str,
    transformation_rule: Optional[str] = None,
    notebook_template: Optional[str] = None,
    learned_from: Optional[str] = None
) -> Dict[str, Any]:
    """Guarda un nuevo patrón aprendido o incrementa su frecuencia y refuerzo."""
    conn = get_db_connection()
    cursor = conn.cursor()
    now = datetime.utcnow().isoformat()
    clean_sig = pattern_signature.strip().lower()
    
    try:
        cursor.execute("SELECT id, times_used, confidence_score FROM learned_patterns WHERE pattern_signature = ?", (clean_sig,))
        row = cursor.fetchone()
        
        if row:
            new_times = row["times_used"] + 1
            new_conf = min(1.0, row["confidence_score"] + 0.01)
            cursor.execute("""
                UPDATE learned_patterns
                SET times_used = ?, confidence_score = ?, updated_at = ?,
                    transformation_rule = COALESCE(?, transformation_rule),
                    notebook_template = COALESCE(?, notebook_template)
                WHERE id = ?
            """, (new_times, new_conf, now, transformation_rule, notebook_template, row["id"]))
            conn.commit()
            return {"id": row["id"], "status": "updated", "times_used": new_times, "confidence": new_conf}
        else:
            cursor.execute("""
                INSERT INTO learned_patterns (
                    pattern_signature, category, operation,
                    transformation_rule, notebook_template,
                    times_used, confidence_score, learned_from,
                    created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, 1, 0.95, ?, ?, ?)
            """, (
                clean_sig,
                category,
                operation,
                transformation_rule,
                notebook_template,
                learned_from or "autonomous_inference",
                now,
                now
            ))
            conn.commit()
            return {"id": cursor.lastrowid, "status": "created", "times_used": 1, "confidence": 0.95}
    finally:
        conn.close()


def find_learned_pattern(pattern_signature: str) -> Optional[Dict[str, Any]]:
    """Busca si el motor ya ha aprendido previamente una regla para esta firma matemática."""
    conn = get_db_connection()
    cursor = conn.cursor()
    clean_sig = pattern_signature.strip().lower()
    cursor.execute("""
        SELECT id, pattern_signature, category, operation,
               transformation_rule, notebook_template, times_used,
               confidence_score, learned_from, created_at, updated_at
        FROM learned_patterns
        WHERE pattern_signature = ?
    """, (clean_sig,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None


def get_all_learned_patterns(limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
    """Devuelve el catálogo de patrones y atajos que el sistema ha aprendido por sí mismo."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, pattern_signature, category, operation,
               transformation_rule, notebook_template, times_used,
               confidence_score, learned_from, created_at, updated_at
        FROM learned_patterns
        ORDER BY times_used DESC, id DESC
        LIMIT ? OFFSET ?
    """, (limit, offset))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_learning_stats() -> Dict[str, Any]:
    """Estadísticas globales del motor de autoaprendizaje."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) as total_patterns, SUM(times_used) as total_activations, AVG(confidence_score) as avg_conf FROM learned_patterns")
    row = cursor.fetchone()
    total_patterns = row["total_patterns"] if row else 0
    total_activations = row["total_activations"] or 0
    avg_conf = round(row["avg_conf"] or 0.0, 2)

    cursor.execute("SELECT category, COUNT(*) as count FROM learned_patterns GROUP BY category")
    by_cat = {r["category"]: r["count"] for r in cursor.fetchall()}

    cursor.execute("SELECT operation, COUNT(*) as count FROM learned_patterns GROUP BY operation")
    by_op = {r["operation"]: r["count"] for r in cursor.fetchall()}

    conn.close()

    return {
        "total_learned_patterns": total_patterns,
        "total_autonomous_activations": total_activations,
        "average_confidence_score": avg_conf,
        "patterns_by_category": by_cat,
        "patterns_by_operation": by_op
    }
