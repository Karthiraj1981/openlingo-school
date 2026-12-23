from typing import Any

DAYS_OF_WEEK = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def build_weekly_schedule_blocks(
    topics: list[dict[str, Any]],
    daily_minutes_budget: int,
    buffer_days: list[str],
) -> list[dict[str, Any]]:
    buffer_set = set(buffer_days)
    blocks: list[dict[str, Any]] = []
    topic_idx = 0

    for day in DAYS_OF_WEEK:
        if day in buffer_set:
            blocks.append(
                {
                    "day": day,
                    "block_type": "buffer_review",
                    "title": "Buffer & Mistake Review",
                    "minutes": max(5, min(15, daily_minutes_budget)),
                }
            )
            continue

        remaining = daily_minutes_budget
        day_items: list[dict[str, Any]] = []
        while remaining >= 5 and topics:
            t = topics[topic_idx % len(topics)]
            alloc = min(remaining, t.get("estimated_minutes", 10))
            day_items.append(
                {
                    "topic_id": t["id"],
                    "topic_title": t["title"],
                    "subject_name": t["subject_name"],
                    "minutes": alloc,
                    "is_review": bool(t.get("needs_review", False)),
                }
            )
            remaining -= alloc
            topic_idx += 1

        blocks.append(
            {
                "day": day,
                "block_type": "study",
                "title": f"{day} Focus ({daily_minutes_budget - remaining}/{daily_minutes_budget} min)",
                "minutes": daily_minutes_budget - remaining,
                "items": day_items,
            }
        )

    return blocks
