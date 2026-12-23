import uuid
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.dependencies import get_current_user, verify_student_access
from app.models import (
    Chapter, GamificationProfile, Reward, StudySession, Subject, Textbook, Topic, TopicMastery, User, WeeklyPlan
)
from app.schemas import (
    ChapterOut, CompleteLessonIn, GamificationProfileOut, LeaguePreferencesIn, RewardOut, TopicOut, WeeklyPlanOut
)

router = APIRouter(prefix="/student", tags=["student"])


@router.get("/path/{student_id}", response_model=list[ChapterOut])
async def get_learning_path(
    student_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[ChapterOut]:
    await verify_student_access(student_id, user, db)

    subj_res = await db.execute(select(Subject).where(Subject.student_id == student_id))
    subjects = subj_res.scalars().all()
    subj_ids = [s.id for s in subjects]

    tb_res = await db.execute(select(Textbook).where(Textbook.subject_id.in_(subj_ids)))
    tb_ids = [tb.id for tb in tb_res.scalars().all()]

    ch_res = await db.execute(
        select(Chapter)
        .where(Chapter.textbook_id.in_(tb_ids), Chapter.is_visible.is_(True))
        .options(selectinload(Chapter.topics).selectinload(Topic.videos))
        .order_by(Chapter.order_index)
    )
    chapters = ch_res.scalars().all()

    mast_res = await db.execute(select(TopicMastery).where(TopicMastery.student_id == student_id))
    mast_map = {m.topic_id: m for m in mast_res.scalars().all()}

    out: list[ChapterOut] = []
    for ch in chapters:
        topics_out: list[TopicOut] = []
        for t in ch.topics:
            if not t.is_visible:
                continue
            m = mast_map.get(t.id)
            t_out = TopicOut.model_validate(t)
            t_out.mastery_score = m.mastery_score if m else 0.0
            t_out.needs_review = m.needs_review if m else False
            topics_out.append(t_out)
        out.append(
            ChapterOut(
                id=ch.id,
                textbook_id=ch.textbook_id,
                title=ch.title,
                order_index=ch.order_index,
                is_visible=ch.is_visible,
                is_locked=ch.is_locked,
                topics=topics_out,
            )
        )
    return out


@router.get("/weekly-plan/{student_id}", response_model=WeeklyPlanOut)
async def get_student_weekly_plan(
    student_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> WeeklyPlanOut:
    await verify_student_access(student_id, user, db)
    res = await db.execute(select(WeeklyPlan).where(WeeklyPlan.student_id == student_id))
    plan = res.scalar_one_or_none()
    if not plan:
        raise HTTPException(status_code=404, detail="Weekly plan not found")
    return WeeklyPlanOut.model_validate(plan)


@router.post("/sessions/complete", response_model=dict)
async def complete_study_session(
    payload: CompleteLessonIn,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    await verify_student_access(payload.student_id, user, db)

    top_res = await db.execute(select(Topic).where(Topic.id == payload.topic_id))
    topic = top_res.scalar_one_or_none()
    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found")

    questions = topic.practice_questions or []
    correct_count = 0
    for q in questions:
        qid = str(q.get("id", ""))
        expected = str(q.get("answer", "")).strip().lower()
        given = str(payload.answers.get(qid, "")).strip().lower()
        if expected and given == expected:
            correct_count += 1

    score_pct = round((correct_count / len(questions)) * 100.0, 1) if questions else 100.0
    xp_earned = 25 if payload.session_type == "lesson" else 20
    if score_pct >= 80.0:
        xp_earned += 10

    now = datetime.now(timezone.utc)
    session = StudySession(
        id=str(uuid.uuid4()),
        student_id=payload.student_id,
        topic_id=topic.id,
        session_type=payload.session_type,
        duration_minutes=payload.duration_minutes,
        score_pct=score_pct,
        xp_earned=xp_earned,
        completed_at=now,
    )
    db.add(session)

    mast_res = await db.execute(
        select(TopicMastery).where(TopicMastery.student_id == payload.student_id, TopicMastery.topic_id == topic.id)
    )
    mastery = mast_res.scalar_one_or_none()
    if not mastery:
        mastery = TopicMastery(
            id=str(uuid.uuid4()),
            student_id=payload.student_id,
            topic_id=topic.id,
            mastery_score=0.0,
            correct_streak=0,
            needs_review=False,
        )
        db.add(mastery)

    delta = (score_pct / 100.0) * 35.0
    mastery.mastery_score = round(min(100.0, mastery.mastery_score + delta), 1)
    mastery.correct_streak = mastery.correct_streak + 1 if score_pct >= 70.0 else 0
    mastery.needs_review = score_pct < 70.0
    mastery.last_reviewed_at = now
    mastery.next_review_at = now + timedelta(days=3 if mastery.mastery_score >= 80 else 1)

    gp_res = await db.execute(select(GamificationProfile).where(GamificationProfile.student_id == payload.student_id))
    gp = gp_res.scalar_one_or_none()
    if gp:
        gp.total_xp += xp_earned
        gp.weekly_xp += xp_earned
        gp.gems += 5
        gp.current_streak_days += 1

    await db.commit()
    return {
        "score_pct": score_pct,
        "xp_earned": xp_earned,
        "gems_earned": 5,
        "mastery_score": mastery.mastery_score,
        "needs_review": mastery.needs_review,
        "total_xp": gp.total_xp if gp else xp_earned,
        "weekly_xp": gp.weekly_xp if gp else xp_earned,
    }


@router.get("/gamification/{student_id}", response_model=GamificationProfileOut)
async def get_gamification_profile(
    student_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> GamificationProfileOut:
    await verify_student_access(student_id, user, db)
    res = await db.execute(select(GamificationProfile).where(GamificationProfile.student_id == student_id))
    gp = res.scalar_one_or_none()
    if not gp:
        raise HTTPException(status_code=404, detail="Gamification profile not found")
    return GamificationProfileOut.model_validate(gp)


@router.patch("/gamification/{student_id}/preferences", response_model=GamificationProfileOut)
async def update_league_preferences(
    student_id: str,
    payload: LeaguePreferencesIn,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> GamificationProfileOut:
    await verify_student_access(student_id, user, db)
    res = await db.execute(select(GamificationProfile).where(GamificationProfile.student_id == student_id))
    gp = res.scalar_one_or_none()
    if not gp:
        raise HTTPException(status_code=404, detail="Gamification profile not found")
    gp.opt_in_league = payload.opt_in_league
    gp.comparison_mode = payload.comparison_mode
    await db.commit()
    await db.refresh(gp)
    return GamificationProfileOut.model_validate(gp)


@router.post("/gamification/{student_id}/streak-freeze", response_model=GamificationProfileOut)
async def activate_streak_freeze(
    student_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> GamificationProfileOut:
    await verify_student_access(student_id, user, db)
    res = await db.execute(select(GamificationProfile).where(GamificationProfile.student_id == student_id))
    gp = res.scalar_one_or_none()
    if not gp:
        raise HTTPException(status_code=404, detail="Gamification profile not found")
    if gp.streak_freezes_available <= 0:
        raise HTTPException(status_code=400, detail="No streak freezes remaining")
    gp.streak_freezes_available -= 1
    await db.commit()
    await db.refresh(gp)
    return GamificationProfileOut.model_validate(gp)


@router.get("/leagues/{student_id}")
async def get_friendly_league(
    student_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    await verify_student_access(student_id, user, db)
    gp_res = await db.execute(select(GamificationProfile).where(GamificationProfile.student_id == student_id))
    gp = gp_res.scalar_one_or_none()
    if not gp:
        raise HTTPException(status_code=404, detail="Gamification profile not found")

    if not gp.opt_in_league:
        return {
            "opted_in": False,
            "comparison_mode": gp.comparison_mode,
            "message": "Friendly league view is currently off. Your focus is on personal mastery and steady habit streaks.",
            "entries": [],
        }

    entries = [
        {"name": "You (Current Learner)", "weekly_xp": gp.weekly_xp, "mastery_avg": 74.0, "tier": gp.league_tier},
        {"name": "Study Buddy Maya", "weekly_xp": max(40, gp.weekly_xp - 15), "mastery_avg": 78.5, "tier": gp.league_tier},
        {"name": "Study Buddy Sam", "weekly_xp": gp.weekly_xp + 20, "mastery_avg": 71.0, "tier": gp.league_tier},
    ]
    if gp.comparison_mode == "mastery_only":
        entries.sort(key=lambda x: x["mastery_avg"], reverse=True)
    else:
        entries.sort(key=lambda x: x["weekly_xp"], reverse=True)

    return {
        "opted_in": True,
        "comparison_mode": gp.comparison_mode,
        "league_tier": gp.league_tier,
        "entries": entries,
    }


@router.get("/rewards/{student_id}", response_model=list[RewardOut])
async def list_rewards(
    student_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[RewardOut]:
    await verify_student_access(student_id, user, db)
    res = await db.execute(select(Reward).where(Reward.student_id == student_id))
    return [RewardOut.model_validate(r) for r in res.scalars().all()]


@router.post("/rewards/{reward_id}/redeem", response_model=dict)
async def redeem_reward(
    reward_id: str,
    student_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    await verify_student_access(student_id, user, db)
    res = await db.execute(select(Reward).where(Reward.id == reward_id, Reward.student_id == student_id))
    reward = res.scalar_one_or_none()
    if not reward:
        raise HTTPException(status_code=404, detail="Reward not found")
    if reward.is_redeemed:
        raise HTTPException(status_code=400, detail="Reward already redeemed")

    gp_res = await db.execute(select(GamificationProfile).where(GamificationProfile.student_id == student_id))
    gp = gp_res.scalar_one_or_none()
    if not gp or gp.gems < reward.gem_cost:
        raise HTTPException(status_code=400, detail="Not enough gems to redeem this reward")

    gp.gems -= reward.gem_cost
    reward.is_redeemed = True
    await db.commit()
    return {"redeemed": True, "reward_id": reward.id, "remaining_gems": gp.gems}
