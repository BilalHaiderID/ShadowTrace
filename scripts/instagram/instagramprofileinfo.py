import instaloader, json, os, requests, shutil
from datetime import datetime

def get_instagram_info(username, out_dir="output", download_metadata=True, download_postmedia=True):
    os.makedirs(out_dir, exist_ok=True)
    media_dir = os.path.join(out_dir, "media")
    if download_postmedia:os.makedirs(media_dir, exist_ok=True)
    L = instaloader.Instaloader(download_comments=False, save_metadata=False)
    result = {"username": username, "collected_at": datetime.utcnow().isoformat() + "Z"}
    try:
        profile = instaloader.Profile.from_username(L.context, username)
        result["profile"] = {
            "userid": profile.userid,
            "full_name": profile.full_name,
            "biography": profile.biography,
            "external_url": profile.external_url,
            "is_private": profile.is_private,
            "is_verified": profile.is_verified,
            "media_count": profile.mediacount,
            "followers_count": profile.followers,
            "followees_count": profile.followees,
            "profile_pic_url": profile.profile_pic_url,
        }
        if download_postmedia and profile.profile_pic_url:
            try:
                pic_response = requests.get(profile.profile_pic_url)
                if pic_response.status_code == 200:
                    pic_path = os.path.join(media_dir, f"{username}_profile_pic.jpg")
                    with open(pic_path, "wb") as f:f.write(pic_response.content)
                    result["profile_pic_downloaded_to"] = pic_path
            except Exception as e:result["profile_pic_error"] = str(e)

        result["posts"] = []
        if download_metadata:
            for post in profile.get_posts():
                post_data = {
                    "shortcode": post.shortcode,
                    "url": f"https://www.instagram.com/p/{post.shortcode}/",
                    "is_video": post.is_video,
                    "caption": post.caption,
                    "likes": post.likes,
                    "comments": post.comments,
                    "date": post.date_utc.isoformat(),}
                if download_postmedia:
                    try:
                        temp_dir = os.path.join(media_dir, "temp_dl")
                        os.makedirs(temp_dir, exist_ok=True)
                        L.download_post(post, target=temp_dir)
                        for file in os.listdir(temp_dir):
                            src = os.path.join(temp_dir, file)
                            ext = os.path.splitext(file)[1]
                            dest = os.path.join(media_dir, f"{username}_{post.shortcode}{ext}")
                            shutil.move(src, dest)
                            post_data["downloaded_to"] = dest
                        os.rmdir(temp_dir)
                    except Exception as e:post_data["download_error"] = str(e)
                result["posts"].append(post_data)
        out_path = os.path.join(out_dir, f"{username}_profile.json")
        with open(out_path, "w", encoding="utf-8") as f:json.dump(result, f, indent=2, ensure_ascii=False)
        result["output_file"] = out_path
    except Exception as e:result["error"] = str(e)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return result