#!/usr/bin/env python3
"""
HP YouTube データ更新スクリプト
週1回実行して index.html の動画データ・チャンネル統計を最新に更新する
"""

import os
import sys
import json
import re
import urllib.request
import urllib.parse
from datetime import datetime
from pathlib import Path

# APIキーは同じフォルダの apikey.txt から読み込む（このファイルはgitに上げない）
# 環境変数 YOUTUBE_API_KEY があればそちらを優先
KEY_FILE = Path(__file__).parent / "apikey.txt"
API_KEY = os.environ.get("YOUTUBE_API_KEY", "")
if not API_KEY and KEY_FILE.exists():
    API_KEY = KEY_FILE.read_text(encoding="utf-8").strip()
if not API_KEY:
    print("ERROR: APIキーが見つかりません。")
    print(f"  {KEY_FILE} を作り、その中にYouTube APIキーだけを書いてください。")
    sys.exit(1)

HTML_PATH = Path(__file__).parent / "index.html"
BASE_URL = "https://www.googleapis.com/youtube/v3"

OLD_CHANNEL_ID = "UCDo0X8twOkIBpBTRaftq3MQ"
NEW_CHANNEL_HANDLE = "りくのシンガポール"


def api_get(endpoint, params):
    params["key"] = API_KEY
    url = f"{BASE_URL}/{endpoint}?" + urllib.parse.urlencode(params, quote_via=urllib.parse.quote)
    req = urllib.request.Request(url, headers={"Referer": "https://riku-hirata.netlify.app/"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode("utf-8"))


def get_channel_info(channel_id=None, handle=None):
    params = {"part": "statistics,contentDetails"}
    if handle:
        params["forHandle"] = handle
    else:
        params["id"] = channel_id
    data = api_get("channels", params)
    if not data.get("items"):
        return None
    item = data["items"][0]
    stats = item["statistics"]
    return {
        "id": item["id"],
        "subs": int(stats.get("subscriberCount", 0)),
        "views": int(stats.get("viewCount", 0)),
        "videos": int(stats.get("videoCount", 0)),
        "uploads": item["contentDetails"]["relatedPlaylists"]["uploads"],
    }


def get_playlist_video_ids(playlist_id, max_results=50):
    ids = []
    params = {
        "part": "contentDetails",
        "playlistId": playlist_id,
        "maxResults": min(max_results, 50),
    }
    while len(ids) < max_results:
        data = api_get("playlistItems", params)
        for item in data.get("items", []):
            ids.append(item["contentDetails"]["videoId"])
        next_token = data.get("nextPageToken")
        if not next_token or len(ids) >= max_results:
            break
        params["pageToken"] = next_token
    return ids[:max_results]


def get_video_stats(video_ids):
    if not video_ids:
        return []
    results = []
    for i in range(0, len(video_ids), 50):
        batch = video_ids[i:i+50]
        data = api_get("videos", {
            "part": "statistics,snippet",
            "id": ",".join(batch),
        })
        for item in data.get("items", []):
            pub_raw = item["snippet"]["publishedAt"][:10]
            pub = pub_raw.replace("-", ".")
            results.append({
                "id": item["id"],
                "t": item["snippet"]["title"],
                "v": int(item["statistics"].get("viewCount", 0)),
                "d": pub,
            })
    return results


def to_js_str(s):
    return s.replace("\\", "\\\\").replace("'", "\\'")


def to_js_array(videos):
    items = [
        f"{{id:'{v['id']}',t:'{to_js_str(v['t'])}',v:{v['v']},d:'{v['d']}'}}"
        for v in videos
    ]
    return "[" + ",".join(items) + "]"


def to_js_top(videos):
    items = [f"{{t:'{to_js_str(v['t'])}',v:{v['v']}}}" for v in videos]
    return "[" + ",".join(items) + "]"


def main():
    print(f"=== HP YouTube 更新 {datetime.now().strftime('%Y-%m-%d %H:%M')} ===\n")

    # ── 新チャンネル ──────────────────────────────
    print("新チャンネル（りくのシンガポール）を取得中...")
    new_ch = get_channel_info(handle=NEW_CHANNEL_HANDLE)
    if not new_ch:
        print("  ERROR: 新チャンネルの取得に失敗しました。ハンドル名を確認してください。")
        return

    new_ids = get_playlist_video_ids(new_ch["uploads"], max_results=20)
    new_videos = get_video_stats(new_ids)
    new_videos.sort(key=lambda v: v["d"], reverse=True)
    new_videos = new_videos[:15]
    print(f"  登録者: {new_ch['subs']}人  動画: {len(new_videos)}本 取得")

    # ── 旧チャンネル ──────────────────────────────
    print("旧チャンネル（駿台りくのしん）を取得中...")
    old_ch = get_channel_info(channel_id=OLD_CHANNEL_ID)
    if not old_ch:
        print("  ERROR: 旧チャンネルの取得に失敗しました。")
        return

    old_ids = get_playlist_video_ids(old_ch["uploads"], max_results=250)
    old_all = get_video_stats(old_ids)
    # グリッド表示用: 最新8本
    old_videos = sorted(old_all, key=lambda v: v["d"], reverse=True)[:8]
    # 歴代トップ: 再生数上位8本
    old_top = sorted(old_all, key=lambda v: v["v"], reverse=True)[:8]
    top_views = old_top[0]["v"] if old_top else old_ch["views"]
    print(f"  登録者: {old_ch['subs']}人  総再生: {old_ch['views']:,}回  最高: {top_views:,}回")

    # ── index.html を書き換え ──────────────────────
    print("\nindex.html を更新中...")
    html = HTML_PATH.read_text(encoding="utf-8")

    html = re.sub(
        r"const NEW_VIDEOS=\[.*?\];",
        f"const NEW_VIDEOS={to_js_array(new_videos)};",
        html, flags=re.DOTALL
    )
    html = re.sub(
        r"const OLD_VIDEOS=\[.*?\];",
        f"const OLD_VIDEOS={to_js_array(old_videos)};",
        html, flags=re.DOTALL
    )
    html = re.sub(
        r"const SINGAPORE_SUBSCRIBERS=\d+,",
        f"const SINGAPORE_SUBSCRIBERS={new_ch['subs']},",
        html
    )
    html = re.sub(
        r"const OLD_STATS=\{subs:\d+,views:\d+,videos:\d+,top:\d+\};",
        f"const OLD_STATS={{subs:{old_ch['subs']},views:{old_ch['views']},videos:{old_ch['videos']},top:{top_views}}};",
        html
    )
    html = re.sub(
        r"const OLD_TOP=\[.*?\];",
        f"const OLD_TOP={to_js_top(old_top)};",
        html, flags=re.DOTALL
    )

    now_label = datetime.now().strftime("%Y年%m月")
    html = re.sub(r"YouTubeの数値は\d+年\d+月時点", f"YouTubeの数値は{now_label}時点", html)

    HTML_PATH.write_text(html, encoding="utf-8")

    print(f"\n[完了]")
    print(f"  新チャンネル: 登録者 {new_ch['subs']}人 / 動画 {len(new_videos)}本")
    print(f"  旧チャンネル: 登録者 {old_ch['subs']}人 / 総再生 {old_ch['views']:,}回")
    print(f"  更新日時をフッターに反映: {now_label}時点")


if __name__ == "__main__":
    main()
