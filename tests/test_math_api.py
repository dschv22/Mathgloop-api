import sys
import os

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from main import app

client = TestClient(app)
AUTH_TOKEN = None
AUTH_HEADERS = {}


def test_auth_flow():
    global AUTH_TOKEN, AUTH_HEADERS
    print("=== Testing Authentication (Register & Login) ===")

    # 1. Sin token -> 401
    res_unauth = client.get("/api/v1/calculus/derivative?expr=3*x^2")
    assert res_unauth.status_code == 401
    print(" [OK] Protected endpoint rejects unauthenticated request (401)")

    # 2. Registrar usuario
    import uuid
    uid = uuid.uuid4().hex[:8]
    username = f"user_{uid}"
    email = f"{username}@mathgloop.com"
    reg_payload = {
        "username": username,
        "email": email,
        "password": "password_seguro_2026"
    }
    res_reg = client.post("/api/v1/auth/register", json=reg_payload)
    assert res_reg.status_code == 201
    data_reg = res_reg.json()
    assert "access_token" in data_reg
    print(f" [OK] Registered: {username}")

    # 3. Login
    login_payload = {"username": username, "password": "password_seguro_2026"}
    res_login = client.post("/api/v1/auth/login", json=login_payload)
    assert res_login.status_code == 200
    AUTH_TOKEN = res_login.json()["access_token"]
    AUTH_HEADERS = {"Authorization": f"Bearer {AUTH_TOKEN}"}
    print(f" [OK] Login successful -> Bearer token acquired")

    # 4. /me
    res_me = client.get("/api/v1/auth/me", headers=AUTH_HEADERS)
    assert res_me.status_code == 200
    assert res_me.json()["username"] == username
    print(f" [OK] User profile /me verified")


def test_root_and_rules():
    print("\n=== Testing Root Web Interface & Rules Catalog ===")
    res = client.get("/")
    assert res.status_code == 200
    assert "MathGloop" in res.text
    print(" [OK] Root Web Interface (Apple Style HTML template served)")

    res_login = client.get("/login")
    assert res_login.status_code == 200
    assert "Iniciar Sesión" in res_login.text
    print(" [OK] /login Web Route served")

    res_rules = client.get("/api/v1/rules")
    assert res_rules.status_code == 200
    rules = res_rules.json()
    assert len(rules) >= 5
    print(f" [OK] Rules catalog ({len(rules)} rules registered)")


def test_calculus_derivative():
    print("\n=== Testing Calculus: Derivatives (Authenticated) ===")
    payload = {"expression": "3*x^2 + 5*x - 4", "variable": "x", "order": 1, "show_steps": True}
    res = client.post("/api/v1/calculus/derivative", json=payload, headers=AUTH_HEADERS)
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert "6*x + 5" in data["result"]
    print(f" [OK] Derivative (Polynomial): {data['input_expression']} -> {data['result']}")


def test_calculus_integral():
    print("\n=== Testing Calculus: Integrals (Authenticated) ===")
    payload_indef = {"expression": "3*x^2 + 2*x", "variable": "x", "show_steps": True}
    res_indef = client.post("/api/v1/calculus/integral", json=payload_indef, headers=AUTH_HEADERS)
    assert res_indef.status_code == 200
    data_indef = res_indef.json()
    assert "x**3 + x**2 + C" in data_indef["result"] or "x^3 + x^2 + C" in data_indef["result"]
    print(f" [OK] Indefinite Integral: {data_indef['input_expression']} -> {data_indef['result']}")

    res_def = client.get(f"/api/v1/calculus/integral?expr=3*x^2&a=0&b=2&token={AUTH_TOKEN}")
    assert res_def.status_code == 200
    assert res_def.json()["result"] == "8"
    print(f" [OK] Definite Integral (with query token): Int_0^2 (3*x^2) dx -> 8")


def test_calculus_limit():
    print("\n=== Testing Calculus: Limits (Authenticated) ===")
    payload_lim = {"expression": "(x^2 - 4) / (x - 2)", "variable": "x", "point": "2", "show_steps": True}
    res_lim = client.post("/api/v1/calculus/limit", json=payload_lim, headers=AUTH_HEADERS)
    assert res_lim.status_code == 200
    assert res_lim.json()["result"] == "4"
    print(f" [OK] Indeterminate Limit (0/0) -> 4")


def test_algebra_equation():
    print("\n=== Testing Algebra: Equations (Authenticated) ===")
    payload_lin = {"expression": "2*x + 6 = 0", "variable": "x"}
    res_lin = client.post("/api/v1/algebra/equation", json=payload_lin, headers=AUTH_HEADERS)
    assert res_lin.status_code == 200
    assert "-3" in res_lin.json()["result"]
    print(f" [OK] Linear Equation: 2*x + 6 = 0 -> -3")

    payload_quad = {"expression": "x^2 - 5*x + 6 = 0", "variable": "x", "show_steps": True}
    res_quad = client.post("/api/v1/algebra/equation", json=payload_quad, headers=AUTH_HEADERS)
    assert res_quad.status_code == 200
    assert "2" in res_quad.json()["result"] and "3" in res_quad.json()["result"]
    print(f" [OK] Quadratic Equation: x^2 - 5*x + 6 = 0 -> 2, 3")


def test_algebra_factor():
    print("\n=== Testing Algebra: Factorization ===")
    payload_fac = {"expression": "x^2 - 9"}
    res_fac = client.post("/api/v1/algebra/factor", json=payload_fac, headers=AUTH_HEADERS)
    assert res_fac.status_code == 200
    assert "(x - 3)*(x + 3)" in res_fac.json()["result"]
    print(f" [OK] Factorization: x^2 - 9 -> (x - 3)*(x + 3)")


def test_natural_language_queries():
    print("\n=== Testing Natural Queries (/api/v1/pregunta) ===")
    res = client.get(f"/api/v1/pregunta?f(x)=2x,%20x=2&token={AUTH_TOKEN}")
    assert res.status_code == 200
    data = res.json()
    assert "f(2) = 4" in data["result"]
    assert "f'(2) = 2" in data["result"]
    print(f" [OK] Query 'f(x)=2x, x=2' -> Result: {data['result']}")


def test_classifier():
    print("\n=== Testing Automatic Problem Classifier (/api/v1/classify) ===")
    # Clasificar derivada
    res1 = client.post("/api/v1/classify", json={"query": "derivar f(x) = 3*x^2 + 5"}, headers=AUTH_HEADERS)
    assert res1.status_code == 200
    data1 = res1.json()
    assert data1["category"] == "calculus"
    assert data1["operation"] == "derivative"
    print(f" [OK] Classifier 1: 'derivar f(x)=3x^2+5' -> Category: {data1['category']}, Operation: {data1['operation']} (Conf: {data1['confidence']})")

    # Clasificar ecuación cuadrática
    res2 = client.post("/api/v1/classify", json={"query": "x^2 - 9 = 0"}, headers=AUTH_HEADERS)
    assert res2.status_code == 200
    data2 = res2.json()
    assert data2["category"] == "algebra"
    assert data2["operation"] == "equation"
    print(f" [OK] Classifier 2: 'x^2 - 9 = 0' -> Category: {data2['category']}, Operation: {data2['operation']} (Conf: {data2['confidence']})")


def test_user_history_and_stats():
    print("\n=== Testing User Query History & Stats (/api/v1/history) ===")
    
    # 1. Obtener historial del usuario
    res_hist = client.get("/api/v1/history", headers=AUTH_HEADERS)
    assert res_hist.status_code == 200
    hist_data = res_hist.json()
    assert hist_data["total_records"] > 0
    first_item = hist_data["items"][0]
    print(f" [OK] User history retrieved ({hist_data['total_records']} queries saved). Latest: {first_item['expression']} -> {first_item['result']}")

    # 2. Obtener detalle de una consulta específica
    item_id = first_item["id"]
    res_single = client.get(f"/api/v1/history/{item_id}", headers=AUTH_HEADERS)
    assert res_single.status_code == 200
    assert res_single.json()["id"] == item_id
    print(f" [OK] Single history item #{item_id} retrieved")

    # 3. Obtener estadísticas del usuario
    res_stats = client.get("/api/v1/history/stats", headers=AUTH_HEADERS)
    assert res_stats.status_code == 200
    stats = res_stats.json()
    assert stats["total_queries"] >= 5
    assert "calculus" in stats["queries_by_category"]
    assert "algebra" in stats["queries_by_category"]
    print(f" [OK] User stats: {stats['total_queries']} total queries | By category: {stats['queries_by_category']} | Avg time: {stats['average_execution_time_ms']}ms")

def test_auto_repair_and_learning():
    print("\n=== Testing Autonomous Self-Repair & Auto-Completion ===")
    # 1. Multiplicación implícita y función en español: 'sen(2x)'
    res1 = client.get(f"/api/v1/pregunta?q=derivar sen(2x)&token={AUTH_TOKEN}")
    assert res1.status_code == 200
    data1 = res1.json()
    assert "2*cos(2*x)" in str(data1["result"]) or "2*cos(2x)" in str(data1["result"])
    print(f" [OK] Auto-repair & Spanish translation: 'derivar sen(2x)' -> {data1['result']}")

    # 2. Paréntesis desbalanceados y multiplicación implícita: '3(x+1'
    res2 = client.post("/api/v1/algebra/simplify", json={"expression": "3(x+1", "operation": "expand"}, headers=AUTH_HEADERS)
    assert res2.status_code == 200
    assert "3*x + 3" in res2.json()["result"]
    print(f" [OK] Auto-parenthesis balance & expansion: '3(x+1' -> {res2.json()['result']}")


def test_learning_endpoints():
    print("\n=== Testing Self-Learning Endpoints (/api/v1/learning) ===")
    # 1. Obtener estadísticas de aprendizaje
    res_stats = client.get("/api/v1/learning/stats", headers=AUTH_HEADERS)
    assert res_stats.status_code == 200
    stats = res_stats.json()
    assert stats["total_learned_patterns"] > 0
    print(f" [OK] Self-learning stats: {stats['total_learned_patterns']} patterns learned, {stats['total_autonomous_activations']} activations (Avg conf: {stats['average_confidence_score']})")

    # 2. Catálogo de patrones aprendidos
    res_pats = client.get("/api/v1/learning/patterns", headers=AUTH_HEADERS)
    assert res_pats.status_code == 200
    assert res_pats.json()["total_returned"] > 0
    print(f" [OK] Learned patterns catalog retrieved ({res_pats.json()['total_returned']} patterns)")

    # 3. Enseñar nuevo atajo matemático
    teach_payload = {
        "pattern_signature": "regla_tan_custom",
        "category": "calculus",
        "operation": "derivative",
        "transformation_rule": "d/dx [tan(x)] = sec^2(x)",
        "notebook_template": "Aplicar identidad secante cuadrada"
    }
    res_teach = client.post("/api/v1/learning/teach", json=teach_payload, headers=AUTH_HEADERS)
    assert res_teach.status_code == 200
    assert res_teach.json()["success"] is True
    print(f" [OK] Custom pattern taught successfully: regla_tan_custom")


def test_ai_endpoints():
    print("\n=== Testing AI & ChatGPT Endpoints (/api/v1/ai) ===")
    # 1. Status del servicio ChatGPT
    res_status = client.get("/api/v1/ai/status", headers=AUTH_HEADERS)
    assert res_status.status_code == 200
    data = res_status.json()
    assert "chatgpt_enabled" in data
    print(f" [OK] AI ChatGPT Status: enabled={data['chatgpt_enabled']} | provider={data['provider']}")


if __name__ == "__main__":
    test_auth_flow()
    test_root_and_rules()
    test_calculus_derivative()
    test_calculus_integral()
    test_calculus_limit()
    test_algebra_equation()
    test_algebra_factor()
    test_natural_language_queries()
    test_classifier()
    test_user_history_and_stats()
    test_auto_repair_and_learning()
    test_learning_endpoints()
    test_ai_endpoints()
    print("\n==============================================================")
    print(" >>> ALL TESTS (AUTH, MATH, AI CHATGPT, HISTORY) PASSED! <<<")
    print("==============================================================")
