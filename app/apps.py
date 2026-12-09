"""Apps shown on the site's Apps page (apps table)."""
from datetime import datetime
from typing import List, Optional

from app.db_models import AppRow
from app.models import App, AppCreate, AppUpdate
from app.storage import Database, table

# Optional text fields: the admin form sends "" when left blank, stored as null
_OPTIONAL = ("icon", "download", "releases", "snap_store")


def _apps(db: Database):
    return table(db, AppRow)


def _to_app(row: dict) -> App:
    return App(**{**row, "id": str(row["id"]), "tags": row["tags"] or []})


def _clean(values: dict) -> dict:
    return {k: (None if k in _OPTIONAL and v == "" else v) for k, v in values.items()}


def list_apps(db: Database) -> List[App]:
    """Every app in page order (position, then oldest first)"""
    apps = [_to_app(row) for row in _apps(db).all()]
    apps.sort(key=lambda a: (a.position, int(a.id)))
    return apps


def get_app(db: Database, app_id: str) -> Optional[App]:
    if not app_id.isdigit():
        return None
    row = _apps(db).get(id=int(app_id))
    return _to_app(row) if row else None


def create_app(db: Database, payload: AppCreate) -> App:
    now = datetime.now()
    # Every column sent explicitly: over Supabase's REST API, SQLAlchemy
    # column defaults don't apply
    row = _apps(db).insert({**_clean(payload.model_dump()), "created_at": now, "updated_at": now})
    return _to_app(row)


def update_app(db: Database, app_id: str, payload: AppUpdate) -> Optional[App]:
    if not app_id.isdigit():
        return None
    # exclude_unset (not exclude_none) so a field can be cleared by sending null or ""
    values = {**_clean(payload.model_dump(exclude_unset=True)), "updated_at": datetime.now()}
    for required in ("name", "summary", "url", "tags", "position"):
        if values.get(required, ...) is None:
            values.pop(required)
    row = _apps(db).update(values, id=int(app_id))
    return _to_app(row) if row else None


def delete_app(db: Database, app_id: str) -> bool:
    if not app_id.isdigit():
        return False
    return _apps(db).delete(id=int(app_id))
