# reddit.py
import os
import random
import asyncpraw
from dotenv import load_dotenv
from protocol import get_used_story_ids

load_dotenv()
LONG_STORY_SUBS = [
    "nosleep", "TIFU", "TrueOffMyChest", "prorevenge",
    "entitledparents", "relationships", "OffMyChest", "AskReddit", "AITA"
]

MIN_BODY_LENGTH = 200
MIN_BODY_LENGTH_FALLBACK = 60

REDDIT_CLIENT_ID = os.getenv("PERSONAL_USE_SCRIPT")
REDDIT_CLIENT_SECRET = os.getenv("API_KEY_REDDIT")
REDDIT_USER_AGENT = "trending_video_bot by /u/yourusername"

async def fetch_one_random_post(limit_per_sub=5):
    if not REDDIT_CLIENT_ID or not REDDIT_CLIENT_SECRET:
        raise RuntimeError("Reddit credentials missing.")

    reddit = asyncpraw.Reddit(
        client_id=REDDIT_CLIENT_ID,
        client_secret=REDDIT_CLIENT_SECRET,
        user_agent=REDDIT_USER_AGENT,
    )

    used = get_used_story_ids()
    candidates = []

    try:
        subs = LONG_STORY_SUBS.copy()
        random.shuffle(subs)

        for sub in subs:
            try:
                subreddit = await reddit.subreddit(sub)
                for sort in ["hot", "new", "top", "rising"]:
                    method = getattr(subreddit, sort)
                    async for post in method(limit=limit_per_sub * 2):
                        text = (post.selftext or "").strip()
                        if post.id in used or len(text) < MIN_BODY_LENGTH:
                            continue
                        candidates.append({"id": post.id, "title": post.title or "", "content": text})
                    if candidates:
                        break
            except Exception as e:
                print(f"[REDDIT] Failed r/{sub}: {e}")
            if candidates:
                break

        if not candidates:
            subreddit = await reddit.subreddit("all")
            for sort in ["hot", "new", "top", "rising"]:
                method = getattr(subreddit, sort)
                async for post in method(limit=100):
                    text = (post.selftext or "").strip()
                    if post.id in used or len(text) < MIN_BODY_LENGTH_FALLBACK:
                        continue
                    candidates.append({"id": post.id, "title": post.title or "", "content": text})
                if candidates:
                    break

        if not candidates:
            return None
        return random.choice(candidates)

    finally:
        await reddit.close()
