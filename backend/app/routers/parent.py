import uuid
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.dependencies import require_parent, verify_student_access
from app.models import (
    Chapter, GamificationProfile, Reward, Subject, Textbook, Topic, TopicMastery, User, VideoResource, WeeklyPlan
)
from app.schemas import (
    ChapterOut, ParentDashboardOut, RewardCreateIn, RewardOut, TextbookUploadIn,
    TopicOut, TopicUpdateIn, VideoApproveSwapIn, VideoResourceOut, WeeklyPlanOut, WeeklyPlanUpdateIn
)
from app.services.curriculum_parser import extract_text_from_pdf_bytes, parse_syllabus_into_chapters
from app.services.scheduler import build_weekly_schedule_blocks
from app.services.video_curator import extract_youtube_video_id, suggest_video_for_topic

router = APIRouter(prefix="/parent", tags=["parent"])


@router.get("/dashboard/{student_id}", response_model=ParentDashboardOut)
async def get_parent_dashboard(
    student_id: str,
    user: User = Depends(require_parent),
    db: AsyncSession = Depends(get_db),
) -> ParentDashboardOut:
    student = await verify_student_access(student_id, user, db)

    gp_res = await db.execute(select(GamificationProfile).where(GamificationProfile.student_id == student_id))
    gp = gp_res.scalar_one_or_none()

    mastery_res = await db.execute(select(TopicMastery).where(TopicMastery.student_id == student_id))
    masteries = mastery_res.scalars().all()
    avg_mastery = round(sum(m.mastery_score for m in masteries) / len(masteries), 1) if masteries else 0.0

    topics_res = await db.execute(select(Topic).options(selectinload(Topic.videos)))
    all_topics = {t.id: t for t in topics_res.scalars().all()}

    weak_topics = []
    for m in masteries:
        if m.needs_review or m.mastery_score < 70.0:
            t = all_topics.get(m.topic_id)
            weak_topics.append(
                {
                    "topic_id": m.topic_id,
                    "title": t.title if t else "Topic",
                    "mastery_score": m.mastery_score,
                    "needs_review": m.needs_review,
                }
            )

    vid_res = await db.execute(
        select(VideoResource).where(VideoResource.status.in_(["pending_review", "broken"]))
    )
    pending_videos = [VideoResourceOut.model_validate(v) for v in vid_res.scalars().all()]

    plan_res = await db.execute(select(WeeklyPlan).where(WeeklyPlan.student_id == student_id))
    plan = plan_res.scalar_one_or_none()

    return ParentDashboardOut(
        student_id=student.id,
        student_name=student.full_name,
        total_xp=gp.total_xp if gp else 0,
        weekly_xp=gp.weekly_xp if gp else 0,
        current_streak_days=gp.current_streak_days if gp else 0,
        streak_freezes_available=gp.streak_freezes_available if gp else 0,
        avg_mastery_pct=avg_mastery,
        weak_topics=weak_topics,
        pending_videos=pending_videos,
        weekly_plan=WeeklyPlanOut.model_validate(plan) if plan else None,
    )


@router.post("/textbooks/parse", response_model=list[ChapterOut])
async def parse_textbook_syllabus(
    payload: TextbookUploadIn,
    user: User = Depends(require_parent),
    db: AsyncSession = Depends(get_db),
) -> list[ChapterOut]:
    subj_res = await db.execute(select(Subject).where(Subject.id == payload.subject_id))
    subject = subj_res.scalar_one_or_none()
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")
    await verify_student_access(subject.student_id, user, db)

    textbook = Textbook(
        id=str(uuid.uuid4()),
        subject_id=subject.id,
        uploaded_by_id=user.id,
        title=payload.title,
        grade_level=payload.grade_level,
        term_start=payload.term_start,
        term_end=payload.term_end,
        exam_dates=payload.exam_dates,
        source_filename="syllabus_input.txt",
    )
    db.add(textbook)

    parsed_chapters = parse_syllabus_into_chapters(payload.syllabus_text, subject.name, payload.grade_level)
    created_chapters: list[ChapterOut] = []

    for c_data in parsed_chapters:
        ch = Chapter(
            id=str(uuid.uuid4()),
            textbook_id=textbook.id,
            title=c_data["title"],
            order_index=c_data["order_index"],
            is_visible=True,
            is_locked=False,
        )
        db.add(ch)
        ch_topics_out: list[TopicOut] = []

        for t_data in c_data["topics"]:
            topic = Topic(
                id=str(uuid.uuid4()),
                chapter_id=ch.id,
                title=t_data["title"],
                order_index=t_data["order_index"],
                estimated_minutes=t_data["estimated_minutes"],
                explanation=t_data["explanation"],
                learning_objectives=t_data["learning_objectives"],
                practice_questions=t_data["practice_questions"],
                is_visible=True,
                is_locked=False,
            )
            db.add(topic)
            suggestion = suggest_video_for_topic(topic.title, subject.name)
            vid = VideoResource(
                id=str(uuid.uuid4()),
                topic_id=topic.id,
                title=str(suggestion["title"]),
                channel_name=str(suggestion["channel_name"]),
                youtube_url=str(suggestion["youtube_url"]),
                video_id=str(suggestion["video_id"]),
                start_sec=int(suggestion["start_sec"]),
                status="pending_review",
                is_approved=False,
            )
            db.add(vid)
            db.add(
                TopicMastery(
                    id=str(uuid.uuid4()),
                    student_id=subject.student_id,
                    topic_id=topic.id,
                    mastery_score=0.0,
                    correct_streak=0,
                    needs_review=False,
                )
            )
            ch_topics_out.append(
                TopicOut(
                    id=topic.id,
                    chapter_id=ch.id,
                    title=topic.title,
                    order_index=topic.order_index,
                    estimated_minutes=topic.estimated_minutes,
                    explanation=topic.explanation,
                    learning_objectives=topic.learning_objectives,
                    practice_questions=topic.practice_questions,
                    is_visible=topic.is_visible,
                    is_locked=topic.is_locked,
                    videos=[VideoResourceOut.model_validate(vid)],
                )
            )

        created_chapters.append(
            ChapterOut(
                id=ch.id,
                textbook_id=textbook.id,
                title=ch.title,
                order_index=ch.order_index,
                is_visible=ch.is_visible,
                is_locked=ch.is_locked,
                topics=ch_topics_out,
            )
        )

    await db.commit()
    return created_chapters


@router.post("/textbooks/upload-pdf", response_model=list[ChapterOut])
async def upload_textbook_pdf(
    subject_id: str = Form(...),
    title: str = Form(...),
    grade_level: str = Form(...),
    file: UploadFile = File(...),
    user: User = Depends(require_parent),
    db: AsyncSession = Depends(get_db),
) -> list[ChapterOut]:
    content = await file.read()
    extracted = extract_text_from_pdf_bytes(content) or content.decode("utf-8", errors="ignore")
    payload = TextbookUploadIn(
        subject_id=subject_id,
        title=title,
        grade_level=grade_level,
        syllabus_text=extracted,
    )
    res = await parse_textbook_syllabus(payload, user, db)
    return res


@router.patch("/topics/{topic_id}", response_model=TopicOut)
async def update_topic(
    topic_id: str,
    payload: TopicUpdateIn,
    user: User = Depends(require_parent),
    db: AsyncSession = Depends(get_db),
) -> TopicOut:
    res = await db.execute(select(Topic).options(selectinload(Topic.videos)).where(Topic.id == topic_id))
    topic = res.scalar_one_or_none()
    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found")

    if payload.title is not None:
        topic.title = payload.title
    if payload.explanation is not None:
        topic.explanation = payload.explanation
    if payload.estimated_minutes is not None:
        topic.estimated_minutes = payload.estimated_minutes
    if payload.is_visible is not None:
        topic.is_visible = payload.is_visible
    if payload.is_locked is not None:
        topic.is_locked = payload.is_locked
    if payload.order_index is not None:
        topic.order_index = payload.order_index

    await db.commit()
    await db.refresh(topic)
    return TopicOut.model_validate(topic)


@router.post("/videos/{video_id}/curate", response_model=VideoResourceOut)
async def curate_video(
    video_id: str,
    payload: VideoApproveSwapIn,
    user: User = Depends(require_parent),
    db: AsyncSession = Depends(get_db),
) -> VideoResourceOut:
    res = await db.execute(select(VideoResource).where(VideoResource.id == video_id))
    video = res.scalar_one_or_none()
    if not video:
        raise HTTPException(status_code=404, detail="Video resource not found")

    if payload.action == "approve":
        video.status = "approved"
        video.is_approved = True
        video.start_sec = payload.start_sec
        video.end_sec = payload.end_sec
        if payload.notes is not None:
            video.notes = payload.notes
    elif payload.action == "flag_broken":
        video.status = "broken"
        video.is_approved = False
        if payload.notes is not None:
            video.notes = payload.notes
    elif payload.action == "swap":
        if not payload.youtube_url:
            raise HTTPException(status_code=400, detail="youtube_url is required when swapping a video")
        old_id = video.id
        video.status = "swapped"
        video.is_approved = True
        video.swapped_from_id = old_id
        video.youtube_url = payload.youtube_url
        video.video_id = extract_youtube_video_id(payload.youtube_url)
        video.start_sec = payload.start_sec
        video.end_sec = payload.end_sec
        if payload.title:
            video.title = payload.title
        if payload.channel_name:
            video.channel_name = payload.channel_name
        if payload.notes is not None:
            video.notes = payload.notes

    await db.commit()
    await db.refresh(video)
    return VideoResourceOut.model_validate(video)


@router.put("/weekly-plans/{student_id}", response_model=WeeklyPlanOut)
async def update_weekly_plan(
    student_id: str,
    payload: WeeklyPlanUpdateIn,
    user: User = Depends(require_parent),
    db: AsyncSession = Depends(get_db),
) -> WeeklyPlanOut:
    await verify_student_access(student_id, user, db)
    res = await db.execute(select(WeeklyPlan).where(WeeklyPlan.student_id == student_id))
    plan = res.scalar_one_or_none()
    if not plan:
        plan = WeeklyPlan(
            id=str(uuid.uuid4()),
            student_id=student_id,
            week_label="Current School Week",
            daily_minutes_budget=20,
            buffer_days=["Sunday"],
            schedule_blocks=[],
        )
        db.add(plan)

    if payload.daily_minutes_budget is not None:
        plan.daily_minutes_budget = payload.daily_minutes_budget
    if payload.buffer_days is not None:
        plan.buffer_days = payload.buffer_days

    if payload.regenerate:
        subj_res = await db.execute(select(Subject).where(Subject.student_id == student_id, Subject.is_locked.is_(False)))
        subjects = subj_res.scalars().all()
        subj_map = {s.id: s.name for s in subjects}

        tb_res = await db.execute(select(Textbook).where(Textbook.subject_id.in_(list(subj_map.keys()))))
        tb_to_subj = {tb.id: subj_map[tb.subject_id] for tb in tb_res.scalars().all()}

        ch_res = await db.execute(
            select(Chapter).where(Chapter.textbook_id.in_(list(tb_to_subj.keys())), Chapter.is_visible.is_(True), Chapter.is_locked.is_(False))
        )
        ch_to_subj = {ch.id: tb_to_subj[ch.textbook_id] for ch in ch_res.scalars().all()}

        top_res = await db.execute(
            select(Topic).where(Topic.chapter_id.in_(list(ch_to_subj.keys())), Topic.is_visible.is_(True), Topic.is_locked.is_(False))
            .order_by(Topic.order_index)
        )
        topics = top_res.scalars().all()

        mast_res = await db.execute(select(TopicMastery).where(TopicMastery.student_id == student_id))
        mast_map = {m.topic_id: m for m in mast_res.scalars().all()}

        flat_topics = [
            {
                "id": t.id,
                "title": t.title,
                "subject_name": ch_to_subj[t.chapter_id],
                "estimated_minutes": t.estimated_minutes,
                "needs_review": mast_map[t.id].needs_review if t.id in mast_map else False,
            }
            for t in topics
        ]
        plan.schedule_blocks = build_weekly_schedule_blocks(flat_topics, plan.daily_minutes_budget, plan.buffer_days)

    await db.commit()
    await db.refresh(plan)
    return WeeklyPlanOut.model_validate(plan)


@router.post("/rewards", response_model=RewardOut)
async def create_reward(
    payload: RewardCreateIn,
    user: User = Depends(require_parent),
    db: AsyncSession = Depends(get_db),
) -> RewardOut:
    await verify_student_access(payload.student_id, user, db)
    reward = Reward(
        id=str(uuid.uuid4()),
        student_id=payload.student_id,
        created_by_id=user.id,
        title=payload.title,
        description=payload.description,
        gem_cost=payload.gem_cost,
        is_redeemed=False,
    )
    db.add(reward)
    await db.commit()
    await db.refresh(reward)
    return RewardOut.model_validate(reward)
