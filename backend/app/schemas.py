from datetime import date, datetime
from typing import Any, Literal
from pydantic import BaseModel, Field


class PracticeQuestion(BaseModel):
    id: str
    type: Literal["multiple_choice", "fill_blank", "matching", "step_by_step"]
    prompt: str
    options: list[str] = Field(default_factory=list)
    answer: str
    hint: str | None = None


class VideoResourceOut(BaseModel):
    id: str
    topic_id: str
    title: str
    channel_name: str
    youtube_url: str
    video_id: str
    start_sec: int
    end_sec: int | None
    status: str
    is_approved: bool
    swapped_from_id: str | None
    notes: str | None

    model_config = {"from_attributes": True}


class VideoApproveSwapIn(BaseModel):
    action: Literal["approve", "swap", "flag_broken"]
    youtube_url: str | None = None
    title: str | None = None
    channel_name: str | None = None
    start_sec: int = 0
    end_sec: int | None = None
    notes: str | None = None


class TopicOut(BaseModel):
    id: str
    chapter_id: str
    title: str
    order_index: int
    estimated_minutes: int
    explanation: str
    learning_objectives: list[str]
    practice_questions: list[dict[str, Any]]
    is_visible: bool
    is_locked: bool
    videos: list[VideoResourceOut] = Field(default_factory=list)
    mastery_score: float = 0.0
    needs_review: bool = False

    model_config = {"from_attributes": True}


class TopicUpdateIn(BaseModel):
    title: str | None = None
    explanation: str | None = None
    estimated_minutes: int | None = None
    is_visible: bool | None = None
    is_locked: bool | None = None
    order_index: int | None = None


class ChapterOut(BaseModel):
    id: str
    textbook_id: str
    title: str
    order_index: int
    is_visible: bool
    is_locked: bool
    topics: list[TopicOut] = Field(default_factory=list)

    model_config = {"from_attributes": True}


class TextbookUploadIn(BaseModel):
    subject_id: str
    title: str
    grade_level: str
    term_start: date | None = None
    term_end: date | None = None
    exam_dates: list[dict[str, Any]] = Field(default_factory=list)
    syllabus_text: str


class WeeklyPlanOut(BaseModel):
    id: str
    student_id: str
    week_label: str
    daily_minutes_budget: int
    buffer_days: list[str]
    schedule_blocks: list[dict[str, Any]]

    model_config = {"from_attributes": True}


class WeeklyPlanUpdateIn(BaseModel):
    daily_minutes_budget: int | None = None
    buffer_days: list[str] | None = None
    regenerate: bool = True


class CompleteLessonIn(BaseModel):
    student_id: str
    topic_id: str
    session_type: Literal["lesson", "review"] = "lesson"
    duration_minutes: int = 10
    answers: dict[str, str] = Field(default_factory=dict)


class GamificationProfileOut(BaseModel):
    id: str
    student_id: str
    total_xp: int
    weekly_xp: int
    gems: int
    current_streak_days: int
    streak_freezes_available: int
    league_tier: str
    opt_in_league: bool
    comparison_mode: str
    badges: list[dict[str, Any]]

    model_config = {"from_attributes": True}


class LeaguePreferencesIn(BaseModel):
    opt_in_league: bool
    comparison_mode: Literal["mastery_and_xp", "mastery_only", "personal_best"] = "mastery_and_xp"


class RewardOut(BaseModel):
    id: str
    student_id: str
    title: str
    description: str | None
    gem_cost: int
    is_redeemed: bool

    model_config = {"from_attributes": True}


class RewardCreateIn(BaseModel):
    student_id: str
    title: str
    description: str | None = None
    gem_cost: int = 60


class ParentDashboardOut(BaseModel):
    student_id: str
    student_name: str
    total_xp: int
    weekly_xp: int
    current_streak_days: int
    streak_freezes_available: int
    avg_mastery_pct: float
    weak_topics: list[dict[str, Any]]
    pending_videos: list[VideoResourceOut]
    weekly_plan: WeeklyPlanOut | None
