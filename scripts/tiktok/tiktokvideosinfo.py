import json
from datetime import datetime
from yt_dlp import YoutubeDL

def tikinfo(username):
    ydl_opts = {"quiet": True, "skip_download": True, "ignoreerrors": True}
    with YoutubeDL(ydl_opts) as ydl:
        try:info = ydl.extract_info(f"https://www.tiktok.com/@{username}", download=False)
        except Exception as e:exit("❌ Failed to extract user page:", e)
        entries = info.get("entries", [])
        if not entries:exit("No videos found for this user.")
        videos_data = []
        for entry in entries:
            ts = entry.get('timestamp')
            ts_human = datetime.utcfromtimestamp(int(ts)).strftime("%Y-%m-%d %H:%M:%S") if ts else ""
            video_info = {
                "url": entry.get("webpage_url") or entry.get("url"),
                "id": entry.get("id"),
                "uploader": entry.get("uploader") or entry.get("uploader_id") or username,
                "caption": entry.get("title") or entry.get("description") or "",
                "uploaded": ts_human,
                "duration_sec": entry.get("duration"),
                "views": entry.get("view_count"),
                "likes": entry.get("like_count") or entry.get("likes"),
                "comments": entry.get("comment_count")}
            videos_data.append(video_info)
        result = {"username": username,"total_videos": len(videos_data),"videos": videos_data}
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return result