from fastapi import APIRouter, Depends, HTTPException

from app import apps as store
from app.auth import get_current_user
from app.db import get_db
from app.models import App, AppCreate, AppListResponse, AppUpdate
from app.storage import Database

router = APIRouter(prefix="/apps", tags=["apps"])


@router.get("", response_model=AppListResponse)
def list_apps(db: Database = Depends(get_db)):
    """Every app, in the order the Apps page shows them (public)"""
    apps = store.list_apps(db)
    return AppListResponse(apps=apps, total=len(apps))


@router.get("/{app_id}", response_model=App)
def get_app(app_id: str, db: Database = Depends(get_db)):
    """Get one app (public)"""
    app = store.get_app(db, app_id)
    if not app:
        raise HTTPException(status_code=404, detail="App not found")
    return app


@router.post("", response_model=App)
def create_app(
    payload: AppCreate,
    current_user: str = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    """Add an app (requires authentication)"""
    return store.create_app(db, payload)


@router.put("/{app_id}", response_model=App)
def update_app(
    app_id: str,
    payload: AppUpdate,
    current_user: str = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    """Update an app; only fields sent are changed (requires authentication)"""
    app = store.update_app(db, app_id, payload)
    if not app:
        raise HTTPException(status_code=404, detail="App not found")
    return app


@router.delete("/{app_id}")
def delete_app(
    app_id: str,
    current_user: str = Depends(get_current_user),
    db: Database = Depends(get_db),
):
    """Delete an app (requires authentication)"""
    if not store.delete_app(db, app_id):
        raise HTTPException(status_code=404, detail="App not found")
    return {"detail": "App deleted successfully"}
