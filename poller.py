#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R.E.D 速报 -> WxPusher 微信推送。可在 GitHub Actions 里定时运行。"""

import json
import os
import sys
import time
import urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
CONFIG = os.path.join(BASE, "config.json")
STATE = os.path.join(BASE, "state.json")

FEED_URL = "https://push.welove.red/api/push/feed?limit=60"
PUSH_URL = "https://wxpusher.zjiecode.com/api/send/message/simple-push"


def log(msg):
    print("[%s] %s" % (time.strftime("%F %T"), msg), flush=True)


def http(url, payload=None):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload else None
    headers = {"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}
    req = urllib.request.Request(
        url, data=data, headers=headers, method="POST" if data else "GET"
    )
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def save(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def send(title, body, spt):
    payload = {"content": body, "summary": title, "contentType": 1, "spt": spt}
    r = http(PUSH_URL, payload)
    return r.get("code") == 1000, r


def wanted(msg, cfg):
    members = cfg.get("members") or []
    cats = cfg.get("categories") or []
    if members and msg.get("member") not in members:
        return False
    if cats and msg.get("category") not in cats:
        return False
    return True


def poll_once(cfg, state):
    spt = os.environ.get("SPT", "").strip() or cfg.get("spt", "")
    if not spt:
        log("没有 SPT 密钥，无法推送（请在仓库 Secrets 里添加 SPT）")
        return 0

    data = http(FEED_URL)
    msgs = data.get("messages") or []
    if not msgs:
        return 0

    last = state.get("last_id")
    if last is None:
        newest = max(m["id"] for m in msgs)
        state["last_id"] = newest
        save(STATE, state)
        log("首次运行，记录最新 id=%s" % newest)
        return 0

    fresh = sorted([m for m in msgs if m["id"] > last], key=lambda x: x["id"])
    sent = 0
    for m in fresh:
        state["last_id"] = max(state["last_id"], m["id"])
        if not wanted(m, cfg):
            save(STATE, state)
            continue
        title = "%s · %s" % (m.get("member"), m.get("category"))
        body = "%s\n%s" % (m.get("title") or "有新内容", m.get("source_time") or "")
        try:
            ok, r = send(title, body, spt)
            if ok:
                sent += 1
                log("推送成功 id=%s %s" % (m["id"], title))
            else:
                log("推送失败 id=%s %s" % (m["id"], r))
        except Exception as e:
            log("推送异常 id=%s %s" % (m["id"], e))
        save(STATE, state)
        time.sleep(1)

    if fresh:
        log("本轮 %d 条新消息，推送 %d 条" % (len(fresh), sent))
    return sent


def main():
    cfg = load(CONFIG, {})
    state = load(STATE, {})

    duration = 0
    for i, a in enumerate(sys.argv):
        if a == "--duration" and i + 1 < len(sys.argv):
            duration = int(sys.argv[i + 1])
        elif a == "--once":
            duration = 0

    interval = int(cfg.get("interval", 30))
    deadline = time.time() + duration if duration else None

    while True:
        try:
            poll_once(cfg, state)
        except Exception as e:
            log("轮询异常: %s" % e)
        if duration and time.time() >= deadline - interval:
            break
        time.sleep(interval)

    save(STATE, state)


if __name__ == "__main__":
    main()
