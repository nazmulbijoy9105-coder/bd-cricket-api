"""
api/dependencies.py
4-tier access control: starter → pro → enterprise → superadmin
All tiers require an approved API key — nothing is public.
"""

from fastapi import Depends, HTTPException, status
from .auth import get_current_user


def _require(allowed: list[str]):
    def dep(user: dict = Depends(get_current_user)) -> dict:
        if not user.get("is_approved"):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Your API key is pending approval. Contact admin@bdcricapi.com"
            )
        if user["role"] not in allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"This endpoint requires one of: {allowed}. Your plan: {user['role']}"
            )
        return user
    return dep


# ── Use as FastAPI Depends() ──────────────────────────────────
get_current_user  = Depends(get_current_user)
starter_required   = Depends(_require(["starter","pro","enterprise","admin","superadmin"]))
pro_required       = Depends(_require(["pro","enterprise","admin","superadmin"]))
enterprise_required= Depends(_require(["enterprise","superadmin"]))
admin_required     = Depends(_require(["admin","superadmin"]))
superadmin_required= Depends(_require(["superadmin"]))
