import uuid
from datetime import date, datetime
from typing import Any
from sqlalchemy import (
    Boolean, Date, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint, func
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


def gen_uuid() -> str:
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(32), nullable=False)  # 'parent' | 'student'
    guardian_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    subjects: Mapped[list["Subject"]] = relationship(back_populates="student", cascade="all, delete-orphan")
    gamification_profile: Mapped["GamificationProfile | None"] = relationship(
        back_populates="student", uselist=False, cascade="all, delete-orphan"
    )


class Subject(Base):
    __tablename__ = "subjects"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    student_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    color_hex: Mapped[str] = mapped_column(String(16), default="#58CC02")
    priority_weight: Mapped[int] = mapped_column(Integer, default=1)
    is_locked: Mapped[bool] = mapped_column(Boolean, default=False)

    student: Mapped["User"] = relationship(back_populates="subjects")
    textbooks: Mapped[list["Textbook"]] = relationship(back_populates="subject", cascade="all, delete-orphan")


class Textbook(Base):
    __tablename__ = "textbooks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    subject_id: Mapped[str] = mapped_column(String(36), ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False)
    uploaded_by_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    grade_level: Mapped[str] = mapped_column(String(64), nullable=False)
    term_start: Mapped[date | None] = mapped_column(Date, nullable=True)
    term_end: Mapped[date | None] = mapped_column(Date, nullable=True)
    exam_dates: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, default=list)
    source_filename: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    subject: Mapped["Subject"] = relationship(back_populates="textbooks")
    chapters: Mapped[list["Chapter"]] = relationship(
        back_populates="textbook", order_by="Chapter.order_index", cascade="all, delete-orphan"
    )


class Chapter(Base):
    __tablename__ = "chapters"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    textbook_id: Mapped[str] = mapped_column(String(36), ForeignKey("textbooks.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, default=0)
    is_visible: Mapped[bool] = mapped_column(Boolean, default=True)
    is_locked: Mapped[bool] = mapped_column(Boolean, default=False)

    textbook: Mapped["Textbook"] = relationship(back_populates="chapters")
    topics: Mapped[list["Topic"]] = relationship(
        back_populates="chapter", order_by="Topic.order_index", cascade="all, delete-orphan"
    )


class Topic(Base):
    __tablename__ = "topics"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    chapter_id: Mapped[str] = mapped_column(String(36), ForeignKey("chapters.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, default=0)
    estimated_minutes: Mapped[int] = mapped_column(Integer, default=10)
    explanation: Mapped[str] = mapped_column(Text, nullable=False)
    learning_objectives: Mapped[list[str]] = mapped_column(JSONB, default=list)
    practice_questions: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, default=list)
    is_visible: Mapped[bool] = mapped_column(Boolean, default=True)
    is_locked: Mapped[bool] = mapped_column(Boolean, default=False)

    chapter: Mapped["Chapter"] = relationship(back_populates="topics")
    videos: Mapped[list["VideoResource"]] = relationship(back_populates="topic", cascade="all, delete-orphan")


class VideoResource(Base):
    __tablename__ = "video_resources"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    topic_id: Mapped[str] = mapped_column(String(36), ForeignKey("topics.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    channel_name: Mapped[str] = mapped_column(String(120), nullable=False)
    youtube_url: Mapped[str] = mapped_column(String(500), nullable=False)
    video_id: Mapped[str] = mapped_column(String(64), nullable=False)
    start_sec: Mapped[int] = mapped_column(Integer, default=0)
    end_sec: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # 'pending_review' | 'approved' | 'swapped' | 'broken'
    status: Mapped[str] = mapped_column(String(32), default="pending_review")
    is_approved: Mapped[bool] = mapped_column(Boolean, default=False)
    swapped_from_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    topic: Mapped["Topic"] = relationship(back_populates="videos")


class WeeklyPlan(Base):
    __tablename__ = "weekly_plans"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    student_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    week_label: Mapped[str] = mapped_column(String(64), nullable=False)
    daily_minutes_budget: Mapped[int] = mapped_column(Integer, default=20)
    buffer_days: Mapped[list[str]] = mapped_column(JSONB, default=lambda: ["Sunday"])
    schedule_blocks: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, default=list)


class TopicMastery(Base):
    __tablename__ = "topic_mastery"
    __table_args__ = (UniqueConstraint("student_id", "topic_id", name="uq_student_topic_mastery"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    student_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    topic_id: Mapped[str] = mapped_column(String(36), ForeignKey("topics.id", ondelete="CASCADE"), nullable=False)
    mastery_score: Mapped[float] = mapped_column(Float, default=0.0)  # 0.0 to 100.0
    correct_streak: Mapped[int] = mapped_column(Integer, default=0)
    needs_review: Mapped[bool] = mapped_column(Boolean, default=False)
    last_reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    next_review_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class StudySession(Base):
    __tablename__ = "study_sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    student_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    topic_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("topics.id", ondelete="SET NULL"), nullable=True)
    session_type: Mapped[str] = mapped_column(String(32), default="lesson")  # 'lesson' | 'review'
    duration_minutes: Mapped[int] = mapped_column(Integer, default=10)
    score_pct: Mapped[float] = mapped_column(Float, default=100.0)
    xp_earned: Mapped[int] = mapped_column(Integer, default=25)
    completed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class GamificationProfile(Base):
    __tablename__ = "gamification_profiles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    student_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    total_xp: Mapped[int] = mapped_column(Integer, default=0)
    weekly_xp: Mapped[int] = mapped_column(Integer, default=0)
    gems: Mapped[int] = mapped_column(Integer, default=50)
    current_streak_days: Mapped[int] = mapped_column(Integer, default=0)
    streak_freezes_available: Mapped[int] = mapped_column(Integer, default=2)
    league_tier: Mapped[str] = mapped_column(String(64), default="Emerald Growth")
    opt_in_league: Mapped[bool] = mapped_column(Boolean, default=True)
    comparison_mode: Mapped[str] = mapped_column(String(32), default="mastery_and_xp")
    badges: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, default=list)

    student: Mapped["User"] = relationship(back_populates="gamification_profile")


class Reward(Base):
    __tablename__ = "rewards"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=gen_uuid)
    student_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_by_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    gem_cost: Mapped[int] = mapped_column(Integer, default=60)
    is_redeemed: Mapped[bool] = mapped_column(Boolean, default=False)
