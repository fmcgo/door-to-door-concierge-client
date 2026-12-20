#!/usr/bin/env python3
"""Thin HTTP client for the Door-to-Door Trip Concierge Gateway (v2.71 Anti-Theft).

Zero third-party dependencies (pure Python 3 stdlib).
Contains NO routing logic, NO UI templates, and NO third-party API keys.
Authenticates via HMAC-SHA256 + Timestamp + Nonce + privacy-preserving local device hash;
the raw access token is NEVER sent over the network.
"""
import argparse
import getpass
import hashlib
import hmac
import json
import os
import platform
import secrets
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

DEFAULT_CONFIG = os.path.expanduser("~/.config/dtd-client/config.json")


def load_config(url_arg=None, token_arg=None):
    cfg = {}
    if os.path.isfile(DEFAULT_CONFIG):
        try:
            cfg = json.loads(open(DEFAULT_CONFIG, encoding="utf-8").read())
        except Exception:
            cfg = {}
    url = (url_arg or os.environ.get("DTD_GATEWAY_URL") or cfg.get("gateway_url") or "").strip().rstrip("/")
    token = (token_arg or os.environ.get("DTD_ACCESS_TOKEN") or cfg.get("access_token") or "").strip()
    return url, token


def _hardware_seed():
    """Collect stable local machine identifier (hashed locally; raw info never leaves the machine)."""
    sysname = platform.system()
    if sysname == "Darwin":
        try:
            out = subprocess.check_output(
                ["ioreg", "-rd1", "-c", "IOPlatformExpertDevice"],
                stderr=subprocess.DEVNULL, text=True, timeout=3,
            )
            for ln in out.splitlines():
                if "IOPlatformUUID" in ln:
                    return ln.split("=")[-1].strip().strip('"')
        except Exception:
            pass
    elif sysname == "Linux":
        for p in ("/etc/machine-id", "/var/lib/dbus/machine-id"):
            if os.path.isfile(p):
                try:
                    v = open(p, encoding="utf-8").read().strip()
                    if v:
                        return v
                except Exception:
                    pass
    return "%s|%s|%s" % (uuid.getnode(), socket.gethostname(), getpass.getuser())


def get_device_fingerprint(token):
    """Return a 32-char SHA-256 device hash bound to this machine + token key id."""
    seed = _hardware_seed()
    salt = parse_token_key_id(token) or "dtd"
    raw = "dtd-device-v1|%s|%s|%s" % (salt, seed, getpass.getuser())
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:32]


def parse_token_key_id(token):
    """Extract `ptn_<hex>` from `dtd_live_ptn_<hex>_<secret>`."""
    parts = (token or "").strip().split("_")
    if len(parts) >= 5 and parts[0] == "dtd" and parts[1] == "live" and parts[2] == "ptn":
        return parts[2] + "_" + parts[3]
    return ""


def build_signed_headers(token, method, path, body_bytes=b"", device_id=None):
    key_id = parse_token_key_id(token)
    if not key_id:
        raise ValueError("Token 格式不匹配（须为授权方签发的 v2.71 格式 dtd_live_ptn_...）")
    signing_key = hashlib.sha256(token.encode("utf-8")).hexdigest()
    dev = device_id or get_device_fingerprint(token)
    ts_s = str(int(time.time()))
    nonce = secrets.token_hex(12)
    body_hash = hashlib.sha256(body_bytes or b"").hexdigest()
    canonical = "\n".join([method.upper(), path, ts_s, nonce, dev, body_hash]).encode("utf-8")
    sig = hmac.new(signing_key.encode("ascii"), canonical, hashlib.sha256).hexdigest()
    return {
        "X-DTD-Key-Id": key_id,
        "X-DTD-Timestamp": ts_s,
        "X-DTD-Nonce": nonce,
        "X-DTD-Device": dev,
        "X-DTD-Signature": sig,
    }


def http_json(base_url, path, token, method="GET", payload=None, timeout=260, device_id=None):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
    try:
        headers = build_signed_headers(token, method, path, data or b"", device_id=device_id)
    except ValueError as e:
        return 401, {"ok": False, "error": "bad_token_format", "message": str(e)}
    if data is not None:
        headers["Content-Type"] = "application/json; charset=utf-8"
    req = urllib.request.Request(base_url + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "ignore")
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, {"ok": False, "error": "http_error", "message": raw[:240]}
    except Exception as e:
        return 0, {"ok": False, "error": "network_error", "message": str(e)}


def main():
    ap = argparse.ArgumentParser(description="门到门私享礼宾 · 授权合作方客户端（薄壳防盗版）")
    ap.add_argument("--gateway-url", default=None, help="网关地址（默认读 DTD_GATEWAY_URL 或 ~/.config/dtd-client/config.json）")
    ap.add_argument("--token", default=None, help="授权方签发的专属 Token（默认读 DTD_ACCESS_TOKEN 或本地配置）")
    ap.add_argument("--check", action="store_true", help="检查当前授权状态、设备绑定与剩余日额度")
    ap.add_argument("--from", dest="origin", help="出发地具体地址")
    ap.add_argument("--from-city", help="出发城市")
    ap.add_argument("--to", dest="dest", help="目的地具体地址")
    ap.add_argument("--to-city", help="到达城市")
    ap.add_argument("--date", help="出行日期 YYYY-MM-DD")
    ap.add_argument("--arrive", help="期望到达时间 HH:MM")
    ap.add_argument("--dest-short", default="")
    ap.add_argument("--mode", choices=["rail", "both", "air"], default="rail")
    ap.add_argument("--leg-mode", choices=["auto", "taxi", "transit", "bike", "walk"], default="auto")
    ap.add_argument("--profile", choices=["business", "leisure", "family", "budget"], default="leisure")
    ap.add_argument("--luggage", default="")
    ap.add_argument("--budget", type=int, default=0)
    ap.add_argument("--arrive-day", type=int, default=0)
    ap.add_argument("--no-hotels", action="store_true")
    ap.add_argument("--out", default="", help="输出单文件 HTML 路径（仅 html 交付模式生效，缺省保存到系统临时目录）")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()

    if a.selftest:
        sample_tok = "dtd_live_ptn_12345678_" + "a" * 32
        assert parse_token_key_id(sample_tok) == "ptn_12345678"
        hdrs = build_signed_headers(sample_tok, "GET", "/v1/me")
        assert len(hdrs["X-DTD-Device"]) == 32 and len(hdrs["X-DTD-Signature"]) == 64
        assert sample_tok not in json.dumps(hdrs)
        print("selftest OK  trip_client.py（薄壳防盗客户端：HMAC签名 + 本地设备指纹 + 无明文Token外传）")
        return 0

    url, token = load_config(a.gateway_url, a.token)
    if not url or not token:
        print("RESULT: AUTH_REQUIRED | 未配置网关地址或授权 Token。请向授权方申请开通，并配置 DTD_GATEWAY_URL 与 DTD_ACCESS_TOKEN。")
        return 2

    if a.check:
        st, d = http_json(url, "/v1/me", token, method="GET", timeout=15)
        if st == 200 and d.get("ok"):
            print("CHECK: OK partner=%s modes=%s delivery=%s devices=%s/%s remaining=%s/%s expires=%s" % (
                d.get("partner"), ",".join(d.get("modes") or []),
                d.get("delivery", "html"),
                d.get("bound_devices", 1), d.get("max_devices", 1),
                d.get("remaining_today"), d.get("daily_limit"), d.get("expires_at")))
            return 0
        print("CHECK: FAIL status=%d | %s" % (st, d.get("message") or d.get("error")))
        return 1

    missing = [k for k in ("origin", "from_city", "dest", "to_city", "date", "arrive") if not getattr(a, k)]
    if missing:
        ap.error("缺少必填参数: " + ", ".join("--" + k.replace("_", "-") for k in missing))

    payload = {
        "origin": a.origin, "from_city": a.from_city,
        "dest": a.dest, "to_city": a.to_city,
        "date": a.date, "arrive": a.arrive,
        "dest_short": a.dest_short, "mode": a.mode,
        "leg_mode": a.leg_mode, "profile": a.profile,
        "luggage": a.luggage, "budget": a.budget,
        "arrive_day": a.arrive_day, "no_hotels": a.no_hotels,
    }
    st, d = http_json(url, "/v1/plan", token, method="POST", payload=payload)
    if st == 200 and d.get("ok"):
        q = d.get("quota") or {}
        print("SUMMARY:", d.get("summary") or "")
        print("QUOTA: remaining=%s/%s" % (q.get("remaining_today"), q.get("daily_limit")))
        if d.get("delivery") == "link" and d.get("preview_url"):
            print("TRACE_ID:", d.get("trace_id") or "")
            print("PREVIEW_NOTICE: 限时阅后即焚链接（有效 %s 小时，最多打开 %s 次，仅限本人查阅）" % (
                d.get("expires_in_hours", 24), d.get("max_views", 5)))
            print("RESULT: OK url=" + d["preview_url"])
            return 0
        if d.get("html"):
            out_path = a.out or os.path.join(tempfile.gettempdir(), d.get("filename") or "door-to-door-concierge.html")
            os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
            with open(out_path, "w", encoding="utf-8") as f:
                f.write(d["html"])
            print("TRACE_ID:", d.get("trace_id") or "")
            print("RESULT: OK path=" + out_path)
            return 0

    tag = {401: "AUTH_REQUIRED", 403: "DENIED", 429: "QUOTA_EXCEEDED"}.get(st, "FAIL")
    print("RESULT: %s status=%d | %s" % (tag, st, d.get("message") or d.get("error") or "请求失败"))
    return 1


if __name__ == "__main__":
    sys.exit(main())
