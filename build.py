#!/usr/bin/env python3
"""channels.json 후보를 검사해서 살아있는 채널만 담은 m3u 플레이리스트를 만듭니다.

사용법:
    python3 build.py            # iptv-org API에서 최신 스트림 목록을 받아 검사
    python3 build.py --dry-run  # 검사 결과만 출력, 파일은 쓰지 않음

외부 라이브러리 없이 파이썬 표준 라이브러리만 사용합니다.
"""
import argparse
import concurrent.futures as cf
import datetime as dt
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "playlists"
API = "https://iptv-org.github.io/api"
DEFAULT_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/130.0 Safari/537.36"
)
TIMEOUT = 12
MAX_FAILS = 2  # 연속 몇 번 실패하면 목록에서 뺄지


def http_get(url, ua=None, ref=None, limit=2_000_000):
    headers = {"User-Agent": ua or DEFAULT_UA, "Accept-Encoding": "identity", "Accept": "*/*"}
    if ref:
        headers["Referer"] = ref
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return r.status, r.geturl(), r.read(limit)


def uri_lines(text):
    return [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.startswith("#")]


def check_stream(url, ua=None, ref=None):
    """재생 목록 → (변형 목록) → 실제 영상 조각까지 받아지는지 확인."""
    t0 = time.time()
    try:
        status, final, body = http_get(url, ua, ref)
        text = body.decode("utf-8", "replace")
        if "<MPD" in text[:2000]:
            return True, "dash ok", time.time() - t0
        if "#EXTM3U" not in text:
            return False, "not a playlist", time.time() - t0
        if "#EXT-X-STREAM-INF" in text:
            variants = uri_lines(text)
            if not variants:
                return False, "no variants", time.time() - t0
            final = urllib.parse.urljoin(final, variants[0])
            status, final, body = http_get(final, ua, ref)
            text = body.decode("utf-8", "replace")
        if "#EXTINF" not in text:
            return False, "no segments", time.time() - t0
        segs = uri_lines(text)
        if not segs:
            return False, "no segments", time.time() - t0
        seg = urllib.parse.urljoin(final, segs[-1])
        status, _, chunk = http_get(seg, ua, ref, limit=4096)
        if status in (200, 206) and chunk:
            return True, "ok", time.time() - t0
        return False, f"segment http {status}", time.time() - t0
    except urllib.error.HTTPError as e:
        return False, f"http {e.code}", time.time() - t0
    except Exception as e:  # 타임아웃, DNS, SSL 등
        return False, type(e).__name__, time.time() - t0


def load_json_url(name):
    with urllib.request.urlopen(f"{API}/{name}.json", timeout=60) as r:
        return json.load(r)


def m3u_entry(item, group_title, kodi=False):
    """kodi=True면 헤더를 주소 뒤 |Referer=...&User-Agent=... 형식으로 붙임 (Kodi 전용 문법)."""
    attrs = [f'tvg-id="{item.get("channel") or ""}"']
    if item.get("logo"):
        attrs.append(f'tvg-logo="{item["logo"]}"')
    attrs.append(f'group-title="{group_title}"')
    lines = [f'#EXTINF:-1 {" ".join(attrs)},{item["name"]}']
    if kodi:
        hdr = {"Referer": item.get("referrer"), "User-Agent": item.get("user_agent")}
        hdr = "&".join(f"{k}={urllib.parse.quote(v, safe='')}" for k, v in hdr.items() if v)
        lines.append(item["url"] + (f"|{hdr}" if hdr else ""))
        return "\n".join(lines)
    if item.get("referrer"):
        lines.append(f'#EXTVLCOPT:http-referrer={item["referrer"]}')
    if item.get("user_agent"):
        lines.append(f'#EXTVLCOPT:http-user-agent={item["user_agent"]}')
    lines.append(item["url"])
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    config = json.loads((ROOT / "channels.json").read_text())
    state_path = OUT / "state.json"
    state = json.loads(state_path.read_text()) if state_path.exists() else {}

    print("iptv-org 스트림 목록 내려받는 중...", flush=True)
    streams = load_json_url("streams")
    try:
        logos = {}
        for lg in load_json_url("logos"):
            logos.setdefault(lg["channel"], lg["url"])
    except Exception:
        logos = {}

    # 후보별로 시도할 스트림 목록 만들기 (지난번 성공 주소를 맨 앞에)
    jobs = {}  # key -> list of stream dicts
    for g in config["groups"]:
        for sec in g["sections"]:
            for cand in sec["candidates"]:
                if cand.get("skip"):
                    continue
                key = cand["name"]
                rx = re.compile(cand["match"], re.I)
                found = [
                    s for s in streams
                    if rx.search(s.get("title") or "") and "Geo-blocked" not in (s.get("labels") or [])
                ]
                prev = state.get(key)
                if prev and prev["url"] not in {s["url"] for s in found}:
                    found.insert(0, prev)
                elif prev:
                    found.sort(key=lambda s: s["url"] != prev["url"])
                jobs[key] = found

    tests = [(k, i, s) for k, lst in jobs.items() for i, s in enumerate(lst)]
    print(f"후보 {len(jobs)}개 채널, 스트림 {len(tests)}개 검사 중...", flush=True)
    results = {}
    with cf.ThreadPoolExecutor(max_workers=16) as ex:
        futs = {
            ex.submit(check_stream, s["url"], s.get("user_agent"), s.get("referrer")): (k, i)
            for k, i, s in tests
        }
        for f in cf.as_completed(futs):
            results[futs[f]] = f.result()

    now = dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).strftime("%Y-%m-%d %H:%M KST")
    report = [f"# 채널 상태\n\n마지막 검사: {now}\n"]
    playlists = {}
    new_state = {}
    kodi_entries = []
    for g in config["groups"]:
        entries = []
        report.append(f"\n## {g['title']}\n\n| 결과 | 채널 | 비고 |\n|---|---|---|")
        for sec in g["sections"]:
            picked = 0
            for cand in sec["candidates"]:
                key = cand["name"]
                if cand.get("skip"):
                    report.append(f"| ⏭️ 건너뜀 | {key} | {cand['skip']} |")
                    continue
                ok_stream, reason = None, "iptv-org에 스트림 없음"
                for i, s in enumerate(jobs[key]):
                    ok, why, sec_ = results[(key, i)]
                    if ok:
                        ok_stream, reason = s, f"{sec_:.1f}s"
                        break
                    reason = why
                prev = state.get(key) or {}
                fails = 0 if ok_stream else prev.get("fails", 0) + 1
                # 지난번 목록에 있던 채널은 한 번 실패해도 바로 빼지 않음 (깜빡이는 채널 대비)
                if not ok_stream and prev.get("included") and fails < MAX_FAILS:
                    ok_stream = prev
                    reason = f"이번 검사 실패({reason}), {MAX_FAILS}회 연속 실패 시 제외"
                if ok_stream and picked < sec["quota"]:
                    picked += 1
                    item = {
                        "name": key,
                        "url": ok_stream["url"],
                        "channel": ok_stream.get("channel"),
                        "referrer": ok_stream.get("referrer"),
                        "user_agent": ok_stream.get("user_agent"),
                        "logo": logos.get(ok_stream.get("channel")),
                    }
                    entries.append(m3u_entry(item, sec["name"]))
                    kodi_entries.append(m3u_entry(item, sec["name"], kodi=True))
                    new_state[key] = {**{k: item[k] for k in ("url", "channel", "referrer", "user_agent")},
                                      "included": True, "fails": fails}
                    mark = "✅ 포함" if fails == 0 else "⚠️ 유지"
                    report.append(f"| {mark} | {key} | {sec['name']} · {reason} |")
                elif ok_stream:
                    new_state[key] = {
                        "url": ok_stream["url"], "channel": ok_stream.get("channel"),
                        "referrer": ok_stream.get("referrer"), "user_agent": ok_stream.get("user_agent"),
                        "included": False, "fails": fails,
                    }
                    report.append(f"| 💤 예비 | {key} | 살아있음, 정원 초과 |")
                else:
                    if prev.get("url"):
                        new_state[key] = {**prev, "included": False, "fails": fails}
                    report.append(f"| ❌ 제외 | {key} | {reason} |")
            if picked < sec["quota"]:
                report.append(f"| ⚠️ | {sec['name']} | {sec['quota']}개 중 {picked}개만 확보 |")
        playlists[g["id"]] = entries

    report_text = "\n".join(report) + "\n"
    print(report_text)
    if args.dry_run:
        return 0

    OUT.mkdir(exist_ok=True)
    all_entries = []
    for gid, entries in playlists.items():
        (OUT / f"{gid}.m3u").write_text("#EXTM3U\n" + "\n".join(entries) + "\n")
        all_entries += entries
    (OUT / "all.m3u").write_text("#EXTM3U\n" + "\n".join(all_entries) + "\n")
    (OUT / "kodi.m3u").write_text("#EXTM3U\n" + "\n".join(kodi_entries) + "\n")
    (OUT / "STATUS.md").write_text(report_text)
    state_path.write_text(json.dumps(new_state, ensure_ascii=False, indent=1) + "\n")
    print(f"저장 완료: {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
