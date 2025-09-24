import os
import sys
import yt_dlp
import json


def download_tiktok_videos(username, output_dir="downloads", save_metadata=True):
    if not os.path.exists(output_dir):os.makedirs(output_dir)
    ydl_opts = {
        "outtmpl": os.path.join(output_dir, f"{username}_%(id)s.%(ext)s"),
        "format": "bestvideo+bestaudio/best",   # always pick best available
        "ignoreerrors": True,
        "merge_output_format": "mp4",
        "noplaylist": True,
        "quiet": False}
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info('https://www.tiktok.com/@'+username, download=True)
            if save_metadata and info and "entries" in info:
                meta_file = os.path.join(output_dir, f"{username}_videos.json")
                videos_metadata = []
                for entry in info["entries"]:
                    if not entry:continue
                    video_data = {
                        "id": entry.get("id"),
                        "title": entry.get("title"),
                        "description": entry.get("description"),
                        "upload_date": entry.get("upload_date"),
                        "duration": entry.get("duration"),
                        "view_count": entry.get("view_count"),
                        "like_count": entry.get("like_count"),
                        "comment_count": entry.get("comment_count"),
                        "repost_count": entry.get("repost_count"),
                        "share_count": entry.get("share_count"),
                        "url": entry.get("webpage_url"),
                        "filename": ydl.prepare_filename(entry)}
                    videos_metadata.append(video_data)
                with open(meta_file, "w", encoding="utf-8") as f:json.dump(videos_metadata, f, indent=4, ensure_ascii=False)
        result = {"status": "success","username": username,"output_dir": output_dir}
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return result
    except Exception as e:
        error = {"status": "error","username": username,"error": str(e)}
        print(json.dumps(error, indent=2, ensure_ascii=False))
        return error