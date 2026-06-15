#!/usr/bin/env python3
"""
Arabic TikTok Misinformation Monitor - Scraper
يسحب بيانات المنشورات من TikTok بناءً على هاشتاغات محددة في config.json
"""

import json
import os
import asyncio
from TikTokApi import TikTokApi
from datetime import datetime

# تحميل الإعدادات
with open("config.json", "r", encoding="utf-8") as f:
    config = json.load(f)

HASHTAGS = config.get("hashtags", [])
POSTS_PER_HASHTAG = config.get("posts_per_hashtag", 50)
OUTPUT_DIR = config.get("output_dir", "data")
SESSION_COOKIE = config.get("session_cookie", "")


async def main():
    # إنشاء مجلد المخرجات
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # إعداد TikTokApi
    api_args = {}
    if SESSION_COOKIE:
        api_args["session_opts"] = {"session_id": SESSION_COOKIE}

    async with TikTokApi(**api_args) as api:
        await api.create_sessions(num_sessions=1, sleep_after=3, headless=True)

        all_posts = []

        for hashtag in HASHTAGS:
            print(f"جاري سحب المنشورات للهاشتاغ: #{hashtag}")
            hashtag_posts = []

            try:
                # سحب المنشورات
                async for video in api.hashtag(name=hashtag).videos(
                    count=POSTS_PER_HASHTAG
                ):
                    post_data = {
                        "id": video.id,
                        "desc": video.desc,
                        "create_time": video.create_time,
                        "stats": {
                            "play_count": video.stats.get("play_count", 0),
                            "digg_count": video.stats.get("digg_count", 0),
                            "share_count": video.stats.get("share_count", 0),
                            "comment_count": video.stats.get("comment_count", 0),
                        },
                        "author": {
                            "unique_id": video.author.unique_id,
                            "nickname": video.author.nickname,
                        },
                        "hashtags": [tag.name for tag in video.hashtags],
                        "video_url": f"https://www.tiktok.com/@{video.author.unique_id}/video/{video.id}",
                    }
                    hashtag_posts.append(post_data)
                    all_posts.append(post_data)

                print(f"تم سحب {len(hashtag_posts)} منشور للهاشتاغ #{hashtag}")

                # حفظ بيانات كل هاشتاغ على حدة
                hashtag_dir = os.path.join(OUTPUT_DIR, hashtag)
                os.makedirs(hashtag_dir, exist_ok=True)

                with open(
                    os.path.join(hashtag_dir, "posts.json"), "w", encoding="utf-8"
                ) as f:
                    json.dump(hashtag_posts, f, ensure_ascii=False, indent=2)

            except Exception as e:
                print(f"خطأ في سحب بيانات الهاشتاغ #{hashtag}: {e}")
                print(
                    "ملاحظة: إذا استمر الخطأ، قد تحتاج إلى إضافة session_cookie في ملف config.json"
                )

        # حفظ جميع البيانات معاً
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        all_data_file = os.path.join(OUTPUT_DIR, f"all_posts_{timestamp}.json")
        with open(all_data_file, "w", encoding="utf-8") as f:
            json.dump(all_posts, f, ensure_ascii=False, indent=2)

        print(f"تم الانتهاء بنجاح! تم حفظ البيانات في مجلد {OUTPUT_DIR}")


if __name__ == "__main__":
    asyncio.run(main())
