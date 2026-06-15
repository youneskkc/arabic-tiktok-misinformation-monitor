#!/usr/bin/env python3
"""
Arabic TikTok Misinformation Monitor - Analyzer
يحلل الهاشتاقات المتشاركة ويولد تقريراً إحصائياً
"""

import json
import os
import glob
from collections import Counter
import pandas as pd

OUTPUT_DIR = "data"


def analyze_hashtags():
    # البحث عن جميع ملفات JSON في مجلد البيانات
    json_files = glob.glob(os.path.join(OUTPUT_DIR, "**/posts.json"), recursive=True)

    if not json_files:
        print("لم يتم العثور على بيانات. يرجى تشغيل scraper.py أولاً.")
        return

    all_hashtags = []
    total_posts = 0

    for file in json_files:
        with open(file, "r", encoding="utf-8") as f:
            posts = json.load(f)
            total_posts += len(posts)
            for post in posts:
                all_hashtags.extend(post.get("hashtags", []))

    if total_posts == 0:
        print("لا توجد منشورات لتحليلها.")
        return

    # حساب تكرار الهاشتاقات
    hashtag_counts = Counter(all_hashtags)

    # إنشاء DataFrame للنتائج
    df = pd.DataFrame.from_dict(hashtag_counts, orient="index", columns=["Occurrences"])
    df.index.name = "Hashtag"
    df = df.sort_values(by="Occurrences", ascending=False).reset_index()
    df["Frequency"] = df["Occurrences"] / total_posts

    # حفظ النتائج
    output_file = os.path.join(OUTPUT_DIR, "hashtag_analysis.csv")
    df.to_csv(output_file, index=False, encoding="utf-8-sig")

    print("\n=== تحليل الهاشتاقات المتشاركة ===")
    print(f"إجمالي المنشورات المحللة: {total_posts}")
    print("\nأكثر 15 هاشتاغ تكراراً:")
    print(df.head(15).to_string(index=False))
    print(f"\nتم حفظ النتائج التفصيلية في: {output_file}")

    return df


if __name__ == "__main__":
    analyze_hashtags()
