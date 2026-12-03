"""initial schema

Revision ID: 0001
Revises:
Create Date: 2026-12-03
"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

TS = sa.DateTime(timezone=True)


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("display_name", sa.String(120)),
        sa.Column("created_at", TS, nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "tracked_items",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id", ondelete="CASCADE"),
                  nullable=False),
        sa.Column("query", sa.String(200), nullable=False),
        sa.Column("category", sa.String(60)),
        sa.Column("preferred_unit", sa.String(20)),
        sa.Column("target_price", sa.Numeric(10, 2)),
        sa.Column("drop_percent", sa.Numeric(5, 2), nullable=False, server_default="15"),
        sa.Column("zip_code", sa.String(10)),
        sa.Column("sources", postgresql.ARRAY(sa.String(40)), nullable=False,
                  server_default="{}"),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.true()),
        sa.Column("last_checked_at", TS),
        sa.Column("last_alerted_price", sa.Numeric(10, 4)),
        sa.Column("last_alerted_at", TS),
        sa.Column("created_at", TS, nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_tracked_items_user_id", "tracked_items", ["user_id"])

    op.create_table(
        "price_snapshots",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("tracked_item_id", sa.Integer,
                  sa.ForeignKey("tracked_items.id", ondelete="CASCADE"), nullable=False),
        sa.Column("source", sa.String(40), nullable=False),
        sa.Column("retailer", sa.String(120)),
        sa.Column("title", sa.String(500), nullable=False),
        sa.Column("url", sa.Text),
        sa.Column("image_url", sa.Text),
        sa.Column("price", sa.Numeric(10, 2), nullable=False),
        sa.Column("unit", sa.String(20)),
        sa.Column("unit_price", sa.Numeric(10, 4)),
        sa.Column("captured_at", TS, nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_snapshots_item_time", "price_snapshots",
                    ["tracked_item_id", "captured_at"])

    op.create_table(
        "notifications",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id", ondelete="CASCADE"),
                  nullable=False),
        sa.Column("tracked_item_id", sa.Integer,
                  sa.ForeignKey("tracked_items.id", ondelete="SET NULL")),
        sa.Column("snapshot_id", sa.Integer,
                  sa.ForeignKey("price_snapshots.id", ondelete="SET NULL")),
        sa.Column("reason", sa.String(30), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("message", sa.Text, nullable=False),
        sa.Column("channels", postgresql.ARRAY(sa.String(20)), nullable=False,
                  server_default="{}"),
        sa.Column("is_read", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("emailed_at", TS),
        sa.Column("created_at", TS, nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_notifications_user_id", "notifications", ["user_id"])
    op.create_index("ix_notifications_is_read", "notifications", ["is_read"])


def downgrade() -> None:
    op.drop_table("notifications")
    op.drop_table("price_snapshots")
    op.drop_table("tracked_items")
    op.drop_table("users")
