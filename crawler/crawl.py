#!/usr/bin/env python3
"""
crawl.py - Tai trang tu sources.yaml, luu van ban tho + bang chung goc.

NGUYEN TAC (doc truoc khi sua file nay):
  1. Script nay KHONG chua bat ky so lieu nong hoc nao. Moi thu ghi ra
     deu phai den tu HTML tai ve.
  2. Moi lan crawl deu luu bang chung: URL cuoi cung sau redirect, HTTP status,
     thoi diem tai, hash cua ca bytes goc lan van ban da tach.
  3. That bai thi ghi that bai. Khong thay the bang du lieu mac dinh.
  4. Buoc nay chi TACH VAN BAN. Trich xuat so lieu la extract.py, co nguoi duyet.

Vi pham bat ky diem nao o tren thi crawler tro thanh nguon hallucination.
"""

import argparse
import hashlib
import json
import sys
import time
import urllib.parse
import urllib.robotparser
from datetime import datetime, timezone
from pathlib import Path

import requests
import yaml
from bs4 import BeautifulSoup

BASE = Path(__file__).parent
RAW = BASE / "data" / "raw"
TEXT = BASE / "data" / "text"
MANIFEST = BASE / "data" / "manifest.json"

DELAY = 3           # giay giua 2 request, ton trong ha tang cua ho
TIMEOUT = 20
MIN_TEXT_LEN = 200  # ngan hon nguong nay coi nhu trang khong co noi dung
UA = "NextFarmBot/0.1 (nghien cuu hoc thuat; lien he: lanmmmiannn@gmail.com)"

_robots_cache = {}


def robots_allows(url, verify=True):
    """Kiem tra robots.txt cua host. Tra ve (allowed, note, crawl_delay).

    robots.txt khong tai duoc hoac 404 -> coi la cho phep (theo thong le),
    nhung van ghi lai ly do vao manifest de nguoi doc biet.
    """
    parts = urllib.parse.urlsplit(url)
    origin = f"{parts.scheme}://{parts.netloc}"
    if origin in _robots_cache:
        rp, note = _robots_cache[origin]
    else:
        rp, note = None, None
        try:
            r = requests.get(origin + "/robots.txt",
                             headers={"User-Agent": UA}, timeout=TIMEOUT, verify=verify)
            if r.status_code == 200:
                rp = urllib.robotparser.RobotFileParser()
                rp.parse(r.text.splitlines())
                note = "robots.txt: da doc"
            else:
                note = f"robots.txt: HTTP {r.status_code}, coi nhu cho phep"
        except requests.RequestException as e:
            note = f"robots.txt: khong tai duoc ({type(e).__name__}), coi nhu cho phep"
        _robots_cache[origin] = (rp, note)

    if rp is None:
        return True, note, None
    delay = rp.crawl_delay(UA)
    return rp.can_fetch(UA, url), note, delay


def fetch(url, verify=True):
    """Tra ve (response, error). response=None neu that bai."""
    try:
        r = requests.get(url, headers={"User-Agent": UA},
                         timeout=TIMEOUT, verify=verify)
    except requests.RequestException as e:
        return None, f"{type(e).__name__}: {e}"
    if r.status_code != 200:
        return r, f"HTTP {r.status_code}"
    return r, None


# Cac vung thuong chua noi dung chinh, xep theo do uu tien khi do dai bang nhau.
# Ly do can danh sach nay: nhieu theme (vi du Avada/WordPress cua nso.gov.vn) boc
# ca <main> va <article> ben trong mot the <header>. Neu cu decompose("header")
# nhu ban dau thi mat sach bai viet ma van "chay thanh cong".
CONTENT_SELECTORS = [
    "article", "main", "[role=main]",
    ".post-content", ".entry-content", ".article-content",
    ".news-content", ".content-detail", "#content",
]

# Tag chac chan khong phai noi dung, xoa o moi truong hop.
JUNK_TAGS = ["script", "style", "noscript", "iframe", "svg", "form"]

# Tag khung trang, chi xoa khi phai dung ca <body> (khong tim duoc khoi noi dung).
CHROME_TAGS = ["nav", "footer", "header"]


def _clean_text(node):
    lines = [ln.strip() for ln in node.get_text("\n").splitlines()]
    return "\n".join(ln for ln in lines if ln)


def to_text(content_bytes):
    """Tach van ban hien thi tu bytes goc.

    Tra ve (text, encoding, extractor) — extractor cho biet van ban duoc lay tu
    dau, de nguoi doc manifest biet muc do tin cay cua buoc tach.

    Truyen bytes (khong phai r.text) de BeautifulSoup tu doc charset khai bao
    trong the <meta>. Doan encoding bang r.apparent_encoding hay lam vo dau
    tieng Viet, ma vo dau thi kho tri thuc hong am tham.
    """
    soup = BeautifulSoup(content_bytes, "lxml")
    encoding = soup.original_encoding or "khong ro"
    for tag in soup(JUNK_TAGS):
        tag.decompose()

    best, best_len, best_sel = None, 0, None
    for sel in CONTENT_SELECTORS:
        for el in soup.select(sel):
            n = len(el.get_text(strip=True))
            if n > best_len:
                best, best_len, best_sel = el, n, sel

    if best is not None and best_len >= MIN_TEXT_LEN:
        for tag in best(CHROME_TAGS):
            tag.decompose()
        return _clean_text(best), encoding, best_sel

    # Khong tim duoc khoi noi dung -> dung ca trang, bo phan khung.
    for tag in soup(CHROME_TAGS):
        tag.decompose()
    return _clean_text(soup), encoding, "fallback:body"


def sha256(data):
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def main():
    ap = argparse.ArgumentParser(description="Tai tai lieu ky thuat canh tac tu sources.yaml")
    ap.add_argument("--only", nargs="+", metavar="ID",
                    help="chi crawl cac source id nay (dung khi chay lai nguon loi)")
    ap.add_argument("--insecure", action="store_true",
                    help="bo qua kiem tra chung chi TLS. Chi dung khi nguon nha nuoc "
                         "het han chung chi. Manifest se ghi tls_verified=false.")
    args = ap.parse_args()

    verify = not args.insecure
    if args.insecure:
        print("[!!] Dang chay voi --insecure: KHONG kiem tra chung chi TLS.")
        requests.packages.urllib3.disable_warnings()

    RAW.mkdir(parents=True, exist_ok=True)
    TEXT.mkdir(parents=True, exist_ok=True)

    cfg = yaml.safe_load((BASE / "sources.yaml").read_text(encoding="utf-8"))
    sources = cfg["sources"]
    if args.only:
        sources = [s for s in sources if s["id"] in args.only]
        if not sources:
            print(f"Khong co source id nao khop {args.only}")
            sys.exit(1)

    records = []
    for src in sources:
        sid, url = src["id"], src["url"]
        print(f"[..] {sid}", flush=True)
        now = datetime.now(timezone.utc).isoformat()

        base = {**src, "fetched_at": now, "tls_verified": verify}

        allowed, robots_note, robots_delay = robots_allows(url, verify=verify)
        base["robots_note"] = robots_note
        if not allowed:
            print(f"[--] {sid}: robots.txt khong cho phep, bo qua")
            records.append({**base, "status": "blocked_by_robots"})
            continue

        t0 = time.time()
        r, err = fetch(url, verify=verify)
        elapsed = round((time.time() - t0) * 1000)

        if r is None or err:
            print(f"[XX] {sid}: {err}")
            records.append({**base, "status": "failed", "error": err,
                            "http_status": r.status_code if r is not None else None,
                            "elapsed_ms": elapsed})
            time.sleep(robots_delay or DELAY)
            continue

        text, enc, extractor = to_text(r.content)

        if len(text) < MIN_TEXT_LEN:
            # Tai duoc nhung gan nhu khong co noi dung -> coi la that bai,
            # tuyet doi khong thay the bang du lieu tay.
            print(f"[XX] {sid}: noi dung qua ngan ({len(text)} ky tu)")
            records.append({**base, "status": "empty", "http_status": r.status_code,
                            "text_length": len(text), "extractor": extractor,
                            "elapsed_ms": elapsed})
            time.sleep(robots_delay or DELAY)
            continue

        (RAW / f"{sid}.html").write_bytes(r.content)
        (TEXT / f"{sid}.txt").write_text(text, encoding="utf-8")

        print(f"[OK] {sid}: {len(text)} ky tu (encoding: {enc}, lay tu: {extractor})")
        records.append({
            **base,
            "status": "ok",
            "http_status": r.status_code,
            "final_url": r.url,
            "encoding": enc,
            "extractor": extractor,
            "elapsed_ms": elapsed,
            "text_length": len(text),
            "sha256_raw": sha256(r.content),
            "sha256_text": sha256(text),
            "raw_file": f"data/raw/{sid}.html",
            "text_file": f"data/text/{sid}.txt",
        })
        time.sleep(robots_delay or DELAY)

    # Gop voi manifest cu de lan chay --only khong xoa ket qua cac nguon khac
    old = {}
    if MANIFEST.exists():
        try:
            old = {r["id"]: r for r in json.loads(MANIFEST.read_text(encoding="utf-8"))["records"]}
        except (json.JSONDecodeError, KeyError):
            old = {}
    for rec in records:
        old[rec["id"]] = rec
    merged = list(old.values())

    MANIFEST.write_text(
        json.dumps({"crawled_at": datetime.now(timezone.utc).isoformat(),
                    "user_agent": UA,
                    "records": merged}, ensure_ascii=False, indent=2),
        encoding="utf-8")

    by_status = {}
    for rec in records:
        by_status[rec["status"]] = by_status.get(rec["status"], 0) + 1
    ok = by_status.get("ok", 0)
    print(f"\nXong: {ok}/{len(records)} nguon thanh cong")
    for st, n in sorted(by_status.items()):
        if st != "ok":
            print(f"  {st}: {n}")
    if ok == 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
