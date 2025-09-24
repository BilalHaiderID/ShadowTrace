import re, requests
import json, urllib.parse
from bs4 import BeautifulSoup

def get_user_info(username):
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
    response = requests.get("https://www.tiktok.com/@"+username, headers=headers)
    if response.status_code != 200:return {"error": f"Failed to fetch profile (status code {response.status_code})"}
    try:soup = BeautifulSoup(response.text, 'lxml')
    except:soup = BeautifulSoup(response.text, 'html.parser')
    patterns = {
        "user_id": r'"id":"(\d+)"',
        "unique_id": r'"uniqueId":"(.*?)"',
        "nickname": r'"nickname":"(.*?)"',
        "followers": r'"followerCount":(\d+)',
        "following": r'"followingCount":(\d+)',
        "likes": r'"heartCount":(\d+)',
        "videos_count": r'"videoCount":(\d+)',
        "signature": r'"signature":"(.*?)"',
        "verified": r'"verified":(true|false)',
        "privateAccount": r'"privateAccount":(true|false)',
        "region": r'"region":"(.*?)"',
        "secUid": r'"secUid":"(.*?)"',
        "heart": r'"heart":(\d+)',
        "diggCount": r'"diggCount":(\d+)',
        "friendCount": r'"friendCount":(\d+)',
        "profile_pic": r'"avatarLarger":"(.*?)"'}
    info = {}
    for key, pattern in patterns.items():
        match = re.search(pattern, response.text)
        info[key] = match.group(1) if match else None
    if info.get("profile_pic"):info["profile_pic"] = info["profile_pic"].replace("\\u002F", "/")
    if info.get("signature"):info["signature"] = info["signature"].replace("\\n", "\n")
    social_links = []
    link_urls = re.findall(r'scene=bio_url[^"]*?target=([^"&]+)', response.text)
    for target in link_urls:
        target_decoded = urllib.parse.unquote(target)
        if target_decoded not in social_links:social_links.append(target_decoded)
    info["social_links"] = social_links
    print(json.dumps(info, indent=2, ensure_ascii=False))
    return info