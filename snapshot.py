#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把快报接口快照成 data.json，供网页读取。"""

import json
import time
import urllib.request

FEED = "https://push.welove.red/api/push/feed?limit=100"


def main():
    req = urllib.request.Request(
        FEED,
        headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=25) as r:
        data = json.loads(r.read().decode("utf-8", "replace"))

    out = {
        "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "updated_ts": int(time.time() * 1000),
        "heartbeat": data.get("heartbeat") or {},
        "messages": data.get("messages") or [],
    }

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))

    print("写入 %d 条，快照时间 %s" % (len(out["messages"]), out["updated_at"]))


if __name__ == "__main__":
    main()
