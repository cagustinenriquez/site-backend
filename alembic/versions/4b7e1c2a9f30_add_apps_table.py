"""add apps table, seeded with the apps the site listed before

Revision ID: 4b7e1c2a9f30
Revises: 9de5c2019cd2
Create Date: 2026-12-09 12:00:00.000000

"""
from datetime import datetime
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '4b7e1c2a9f30'
down_revision: Union[str, None] = '9de5c2019cd2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# Until now these lived in the frontend (src/content/profile.ts)
SEED = [
    {
        "name": "OkNetwork (knet)",
        "summary": "A desktop app that watches remote job boards and sends a notification when a new posting matches your skills, desired roles, experience and location. Scores every job 0–100 and tracks your applications on a board.",
        "url": "https://github.com/cagustinenriquez/knet",
        "icon": "/apps/knet.png",
        "tags": ["Electron", "Desktop", "Linux", "macOS"],
        "download": "https://github.com/cagustinenriquez/knet/releases/latest",
        "releases": "cagustinenriquez/knet",
        "snap_store": "oknetwork",
    },
    {
        "name": "ScreenRec Lite",
        "summary": "A minimal screen recorder for Linux that records system audio, not your mic. Pick which apps to capture sound from (Firefox, Zoom, Discord, Spotify and more) with per-app checkboxes.",
        "url": "https://github.com/cagustinenriquez/minimal-screen-recorder",
        "icon": "/apps/screenrec.svg",
        "tags": ["Python", "FFmpeg", "Linux"],
        "download": None,
        "releases": None,
        "snap_store": "screenrec-lite",
    },
    {
        "name": "django-register-tags",
        "summary": "A VS Code extension that makes registering Django models in the admin quick and easy.",
        "url": "https://github.com/agustinenriquez/django-register-tags",
        "icon": None,
        "tags": ["VS Code", "Django"],
        "download": None,
        "releases": None,
        "snap_store": None,
    },
]


def upgrade() -> None:
    apps = op.create_table('apps',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('name', sa.String(length=255), nullable=False),
    sa.Column('summary', sa.Text(), nullable=False),
    sa.Column('url', sa.String(length=500), nullable=False),
    sa.Column('icon', sa.String(length=500), nullable=True),
    sa.Column('tags', sa.JSON(), nullable=False),
    sa.Column('download', sa.String(length=500), nullable=True),
    sa.Column('releases', sa.String(length=255), nullable=True),
    sa.Column('snap_store', sa.String(length=255), nullable=True),
    sa.Column('position', sa.Integer(), nullable=False),
    sa.Column('created_at', sa.DateTime(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sqlite_autoincrement=True
    )

    now = datetime.now()
    op.bulk_insert(apps, [
        {**app, "position": i, "created_at": now, "updated_at": now}
        for i, app in enumerate(SEED)
    ])

    # Same as the other tables: keep Supabase's public REST API (anon key) out
    if op.get_bind().dialect.name == "postgresql":
        op.execute('ALTER TABLE "apps" ENABLE ROW LEVEL SECURITY')


def downgrade() -> None:
    op.drop_table('apps')
