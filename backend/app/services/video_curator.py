import re
from urllib.parse import parse_qs, urlparse


def extract_youtube_video_id(url_or_id: str) -> str:
    val = url_or_id.strip()
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", val):
        return val
    parsed = urlparse(val)
    if "youtu.be" in parsed.netloc:
        return parsed.path.lstrip("/").split("/")[0][:11]
    if "youtube.com" in parsed.netloc:
        qs = parse_qs(parsed.query)
        if "v" in qs and qs["v"]:
            return qs["v"][0][:11]
        parts = [p for p in parsed.path.split("/") if p]
        if len(parts) >= 2 and parts[0] in ("embed", "v", "shorts"):
            return parts[1][:11]
    return val[:11] or "dQw4w9WgXcQ"


def suggest_video_for_topic(topic_title: str, subject_name: str) -> dict[str, str | int]:
    subj = subject_name.lower()
    if "math" in subj or "algebra" in subj or "geometry" in subj or "fraction" in topic_title.lower():
        return {
            "title": f"Mathantics - {topic_title}",
            "channel_name": "Mathantics",
            "youtube_url": "https://www.youtube.com/watch?v=N-Yzzodokbw",
            "video_id": "N-Yzzodokbw",
            "start_sec": 0,
        }
    return {
        "title": f"Concept Breakdown: {topic_title}",
        "channel_name": "Amoeba Sisters / CrashCourse",
        "youtube_url": "https://www.youtube.com/watch?v=URUJD5NEXC8",
        "video_id": "URUJD5NEXC8",
        "start_sec": 0,
    }
