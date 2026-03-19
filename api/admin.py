from fastapi import APIRouter
from .dependencies import admin_required, superadmin_required
from .database import query_db, execute_db

router = APIRouter(prefix="/admin", tags=["Admin"])

@router.get("/stats")
def platform_stats(u=admin_required):
    from .database import query_one
    return {
        "users":         query_one("SELECT COUNT(*) n FROM users")["n"],
        "approved":      query_one("SELECT COUNT(*) n FROM users WHERE is_approved=1")["n"],
        "pending_apps":  query_one("SELECT COUNT(*) n FROM api_applications WHERE status='pending'")["n"],
        "active_subs":   query_one("SELECT COUNT(*) n FROM subscriptions WHERE status='completed'")["n"],
        "matches_total": query_one("SELECT COUNT(*) n FROM matches")["n"],
        "players":       query_one("SELECT COUNT(*) n FROM players")["n"],
    }

@router.get("/users")
def list_users(skip:int=0, limit:int=50, u=superadmin_required):
    return query_db("SELECT user_id,username,email,role,plan,is_approved,calls_limit,created_at FROM users LIMIT ? OFFSET ?", (limit,skip))

@router.get("/applications")
def list_applications(status:str=None, u=admin_required):
    if status:
        return query_db("SELECT * FROM api_applications WHERE status=? ORDER BY created_at DESC", (status,))
    return query_db("SELECT * FROM api_applications ORDER BY created_at DESC")

@router.post("/applications/{app_id}/approve")
def approve_application(app_id:int, plan:str="starter", u=admin_required):
    import random, string
    app = query_db("SELECT * FROM api_applications WHERE app_id=?", (app_id,))[0]
    key = "bdcric_" + "".join(random.choices(string.ascii_letters+string.digits, k=28))
    limits = {"trial":1000,"starter":10000,"pro":100000,"enterprise":999999}
    execute_db("UPDATE api_applications SET status='approved', reviewed_at=CURRENT_TIMESTAMP WHERE app_id=?", (app_id,))
    execute_db("UPDATE users SET api_key=?, role=?, plan=?, is_approved=1, calls_limit=? WHERE email=?",
               (key, plan, plan, limits.get(plan,1000), app["email"]))
    return {"message": f"Approved. API key issued for {app['email']}", "plan": plan}

@router.post("/applications/{app_id}/reject")
def reject_application(app_id:int, reason:str="", u=admin_required):
    execute_db("UPDATE api_applications SET status='rejected', rejection_reason=?, reviewed_at=CURRENT_TIMESTAMP WHERE app_id=?", (reason, app_id))
    return {"message": "Application rejected"}
