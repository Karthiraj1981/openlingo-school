"""initial schema

Revision ID: 001_initial_schema
Revises:
Create Date: 2026-01-01 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("full_name", sa.String(255), nullable=False),
        sa.Column("role", sa.String(32), nullable=False),
        sa.Column("guardian_id", sa.String(36), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "subjects",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("student_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("color_hex", sa.String(16), nullable=False, server_default="#58CC02"),
        sa.Column("priority_weight", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("is_locked", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )

    op.create_table(
        "textbooks",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("subject_id", sa.String(36), sa.ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("uploaded_by_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("grade_level", sa.String(64), nullable=False),
        sa.Column("term_start", sa.Date(), nullable=True),
        sa.Column("term_end", sa.Date(), nullable=True),
        sa.Column("exam_dates", postgresql.JSONB(), nullable=False, server_default="[]"),
        sa.Column("source_filename", sa.String(255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "chapters",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("textbook_id", sa.String(36), sa.ForeignKey("textbooks.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("order_index", sa.Integer(), nullable=False),
        sa.Column("is_visible", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("is_locked", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )

    op.create_table(
        "topics",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("chapter_id", sa.String(36), sa.ForeignKey("chapters.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("order_index", sa.Integer(), nullable=False),
        sa.Column("estimated_minutes", sa.Integer(), nullable=False, server_default="10"),
        sa.Column("explanation", sa.Text(), nullable=False),
        sa.Column("learning_objectives", postgresql.JSONB(), nullable=False, server_default="[]"),
        sa.Column("practice_questions", postgresql.JSONB(), nullable=False, server_default="[]"),
        sa.Column("is_visible", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("is_locked", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )

    op.create_table(
        "video_resources",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("topic_id", sa.String(36), sa.ForeignKey("topics.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("channel_name", sa.String(120), nullable=False),
        sa.Column("youtube_url", sa.String(500), nullable=False),
        sa.Column("video_id", sa.String(64), nullable=False),
        sa.Column("start_sec", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("end_sec", sa.Integer(), nullable=True),
        sa.Column("status", sa.String(32), nullable=False, server_default="pending_review"),
        sa.Column("is_approved", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("swapped_from_id", sa.String(36), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
    )

    op.create_table(
        "weekly_plans",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("student_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("week_label", sa.String(64), nullable=False),
        sa.Column("daily_minutes_budget", sa.Integer(), nullable=False, server_default="20"),
        sa.Column("buffer_days", postgresql.JSONB(), nullable=False, server_default='["Sunday"]'),
        sa.Column("schedule_blocks", postgresql.JSONB(), nullable=False, server_default="[]"),
    )

    op.create_table(
        "topic_mastery",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("student_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("topic_id", sa.String(36), sa.ForeignKey("topics.id", ondelete="CASCADE"), nullable=False),
        sa.Column("mastery_score", sa.Float(), nullable=False, server_default="0.0"),
        sa.Column("correct_streak", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("needs_review", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("last_reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("next_review_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("student_id", "topic_id", name="uq_student_topic_mastery"),
    )

    op.create_table(
        "study_sessions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("student_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("topic_id", sa.String(36), sa.ForeignKey("topics.id", ondelete="SET NULL"), nullable=True),
        sa.Column("session_type", sa.String(32), nullable=False, server_default="lesson"),
        sa.Column("duration_minutes", sa.Integer(), nullable=False, server_default="10"),
        sa.Column("score_pct", sa.Float(), nullable=False, server_default="100.0"),
        sa.Column("xp_earned", sa.Integer(), nullable=False, server_default="25"),
        sa.Column("completed_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "gamification_profiles",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("student_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("total_xp", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("weekly_xp", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("gems", sa.Integer(), nullable=False, server_default="50"),
        sa.Column("current_streak_days", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("streak_freezes_available", sa.Integer(), nullable=False, server_default="2"),
        sa.Column("league_tier", sa.String(64), nullable=False, server_default="Emerald Growth"),
        sa.Column("opt_in_league", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("comparison_mode", sa.String(32), nullable=False, server_default="mastery_and_xp"),
        sa.Column("badges", postgresql.JSONB(), nullable=False, server_default="[]"),
    )

    op.create_table(
        "rewards",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("student_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("created_by_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("gem_cost", sa.Integer(), nullable=False, server_default="60"),
        sa.Column("is_redeemed", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )


def downgrade() -> None:
    op.drop_table("rewards")
    op.drop_table("gamification_profiles")
    op.drop_table("study_sessions")
    op.drop_table("topic_mastery")
    op.drop_table("weekly_plans")
    op.drop_table("video_resources")
    op.drop_table("topics")
    op.drop_table("chapters")
    op.drop_table("textbooks")
    op.drop_table("subjects")
    op.drop_table("users")
