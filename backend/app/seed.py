import asyncio
from datetime import date, datetime, timedelta, timezone
from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models import (
    Chapter, GamificationProfile, Reward, Subject, Textbook, Topic, TopicMastery, User, VideoResource, WeeklyPlan
)
from app.services.scheduler import build_weekly_schedule_blocks

PARENT_ID = "user-parent-1"
STUDENT_ID = "user-student-1"


async def seed() -> None:
    async with AsyncSessionLocal() as db:
        existing = await db.execute(select(User).where(User.id == PARENT_ID))
        if existing.scalar_one_or_none():
            print("Database already seeded.")
            return

        parent = User(
            id=PARENT_ID,
            email="parent@openlingo.local",
            full_name="Alex Rivera (Parent)",
            role="parent",
        )
        student = User(
            id=STUDENT_ID,
            email="leo@openlingo.local",
            full_name="Leo Rivera",
            role="student",
            guardian_id=PARENT_ID,
        )
        db.add_all([parent, student])

        math = Subject(id="subj-math", student_id=STUDENT_ID, name="Mathematics", color_hex="#58CC02", priority_weight=2)
        bio = Subject(id="subj-bio", student_id=STUDENT_ID, name="Biology", color_hex="#1CB0F6", priority_weight=1)
        db.add_all([math, bio])

        tb_math = Textbook(
            id="tb-math-7",
            subject_id=math.id,
            uploaded_by_id=PARENT_ID,
            title="Middle School Algebra & Fractions",
            grade_level="Grade 7",
            term_start=date(2026, 1, 12),
            term_end=date(2026, 6, 15),
            exam_dates=[{"label": "Midterm Exam", "date": "2026-03-20"}],
            source_filename="grade7_math_syllabus.pdf",
        )
        tb_bio = Textbook(
            id="tb-bio-7",
            subject_id=bio.id,
            uploaded_by_id=PARENT_ID,
            title="Cells, Energy & Ecosystems",
            grade_level="Grade 7",
            term_start=date(2026, 1, 12),
            term_end=date(2026, 6, 15),
            exam_dates=[{"label": "Lab Unit Check", "date": "2026-02-28"}],
            source_filename="grade7_biology_syllabus.pdf",
        )
        db.add_all([tb_math, tb_bio])

        ch1 = Chapter(id="ch-1", textbook_id=tb_math.id, title="Chapter 1: Fractions & Ratios", order_index=0)
        ch2 = Chapter(id="ch-2", textbook_id=tb_bio.id, title="Chapter 2: Inside Living Cells", order_index=1)
        db.add_all([ch1, ch2])

        t1 = Topic(
            id="topic-1",
            chapter_id=ch1.id,
            title="Equivalent Fractions & Simplifying",
            order_index=0,
            estimated_minutes=10,
            explanation="Multiplying or dividing numerator and denominator by the same non-zero number keeps the fraction's value identical.",
            learning_objectives=["Find equivalent fractions", "Simplify fractions to lowest terms"],
            practice_questions=[
                {
                    "id": "q1",
                    "type": "multiple_choice",
                    "prompt": "Which fraction is equivalent to 3/4?",
                    "options": ["6/8", "5/8", "3/8"],
                    "answer": "6/8",
                    "hint": "Multiply top and bottom by 2.",
                },
                {
                    "id": "q2",
                    "type": "fill_blank",
                    "prompt": "Simplify 10/15 to lowest terms (write as a/b):",
                    "options": [],
                    "answer": "2/3",
                    "hint": "Divide numerator and denominator by 5.",
                },
            ],
        )
        t2 = Topic(
            id="topic-2",
            chapter_id=ch1.id,
            title="Proportional Ratios in Recipes",
            order_index=1,
            estimated_minutes=10,
            explanation="Ratios compare quantities; scaling a recipe keeps ingredient proportions consistent.",
            learning_objectives=["Write ratios from word problems", "Scale ratios cleanly"],
            practice_questions=[
                {
                    "id": "q3",
                    "type": "multiple_choice",
                    "prompt": "If 2 cups of flour make 1 batch of pancakes, how many cups make 3 batches?",
                    "options": ["6", "4", "5"],
                    "answer": "6",
                    "hint": "2 cups × 3 batches.",
                }
            ],
        )
        t3 = Topic(
            id="topic-3",
            chapter_id=ch2.id,
            title="Mitochondria & Cellular Energy",
            order_index=0,
            estimated_minutes=10,
            explanation="Mitochondria convert chemical energy from sugars into usable ATP energy for cell activities.",
            learning_objectives=["Identify the role of mitochondria", "Connect cellular respiration to energy"],
            practice_questions=[
                {
                    "id": "q4",
                    "type": "multiple_choice",
                    "prompt": "Which organelle is best known for generating usable cell energy (ATP)?",
                    "options": ["Mitochondrion", "Cell wall", "Ribosome"],
                    "answer": "Mitochondrion",
                    "hint": "Often called the powerhouse of the cell.",
                }
            ],
        )
        db.add_all([t1, t2, t3])

        v1 = VideoResource(
            id="vid-1",
            topic_id=t1.id,
            title="Mathantics - Fractions Are Parts",
            channel_name="Mathantics",
            youtube_url="https://www.youtube.com/watch?v=N-Yzzodokbw",
            video_id="N-Yzzodokbw",
            start_sec=0,
            status="approved",
            is_approved=True,
            notes="Approved clear visual intro.",
        )
        v2 = VideoResource(
            id="vid-2",
            topic_id=t2.id,
            title="Mathantics - Ratios And Rates",
            channel_name="Mathantics",
            youtube_url="https://www.youtube.com/watch?v=RQ2nYUBVvA4",
            video_id="RQ2nYUBVvA4",
            start_sec=0,
            status="pending_review",
            is_approved=False,
        )
        v3 = VideoResource(
            id="vid-3",
            topic_id=t3.id,
            title="Cellular Respiration & Mitochondria Overview",
            channel_name="Amoeba Sisters",
            youtube_url="https://www.youtube.com/watch?v=4Eo7JtRA7lg",
            video_id="4Eo7JtRA7lg",
            start_sec=15,
            status="swapped",
            is_approved=True,
            swapped_from_id="vid-old-3",
            notes="Swapped to beginner-friendly walkthrough starting at 0:15.",
        )
        db.add_all([v1, v2, v3])

        now = datetime.now(timezone.utc)
        db.add_all([
            TopicMastery(
                id="tm-1",
                student_id=STUDENT_ID,
                topic_id=t1.id,
                mastery_score=85.0,
                correct_streak=2,
                needs_review=False,
                last_reviewed_at=now - timedelta(days=1),
                next_review_at=now + timedelta(days=2),
            ),
            TopicMastery(
                id="tm-2",
                student_id=STUDENT_ID,
                topic_id=t2.id,
                mastery_score=55.0,
                correct_streak=0,
                needs_review=True,
                last_reviewed_at=now - timedelta(days=3),
                next_review_at=now,
            ),
            TopicMastery(
                id="tm-3",
                student_id=STUDENT_ID,
                topic_id=t3.id,
                mastery_score=40.0,
                correct_streak=0,
                needs_review=False,
            ),
        ])

        blocks = build_weekly_schedule_blocks(
            [
                {"id": t1.id, "title": t1.title, "subject_name": "Mathematics", "estimated_minutes": 10, "needs_review": False},
                {"id": t2.id, "title": t2.title, "subject_name": "Mathematics", "estimated_minutes": 10, "needs_review": True},
                {"id": t3.id, "title": t3.title, "subject_name": "Biology", "estimated_minutes": 10, "needs_review": False},
            ],
            daily_minutes_budget=20,
            buffer_days=["Sunday"],
        )
        db.add(
            WeeklyPlan(
                id="plan-1",
                student_id=STUDENT_ID,
                week_label="Week of Dec 21, 2026",
                daily_minutes_budget=20,
                buffer_days=["Sunday"],
                schedule_blocks=blocks,
            )
        )

        db.add(
            GamificationProfile(
                id="gp-1",
                student_id=STUDENT_ID,
                total_xp=240,
                weekly_xp=110,
                gems=85,
                current_streak_days=6,
                streak_freezes_available=2,
                league_tier="Emerald Growth",
                opt_in_league=True,
                comparison_mode="mastery_and_xp",
                badges=[
                    {"id": "b-streak-5", "title": "5-Day Habit Builder", "description": "Studied 5 days in a row"},
                    {"id": "b-first-mastery", "title": "Fraction Ace", "description": "Reached 80%+ mastery on a topic"},
                ],
            )
        )

        db.add_all([
            Reward(
                id="rew-1",
                student_id=STUDENT_ID,
                created_by_id=PARENT_ID,
                title="Pick Friday Family Movie Night",
                description="Choose the movie and snacks for Friday night.",
                gem_cost=60,
                is_redeemed=False,
            ),
            Reward(
                id="rew-2",
                student_id=STUDENT_ID,
                created_by_id=PARENT_ID,
                title="30 Mins Extra Weekend Gaming",
                description="Redeemable on Saturday or Sunday afternoon.",
                gem_cost=50,
                is_redeemed=False,
            ),
        ])

        await db.commit()
        print("Seeded OpenLingo School database successfully.")


if __name__ == "__main__":
    asyncio.run(seed())
