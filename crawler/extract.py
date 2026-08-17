#!/usr/bin/env python3
"""
extract.py - Tim cac cau chua so lieu trong van ban da crawl.

Output la DE XUAT, chua phai tri thuc. Moi dong deu co verified=false
cho den khi nguoi kiem duyet doc va doi thanh true.

Script nay khong tu quyet dinh gia tri nao la dung. No chi LOC cau va
chi ra vi tri goc de nguoi doc doi chieu.
"""

import json
import re
from pathlib import Path

BASE = Path(__file__).parent
TEXT = BASE / "data" / "text"
MANIFEST = BASE / "data" / "manifest.json"
OUT = BASE / "data" / "candidates.json"

# Mau nhan dien chi so.
#
# LUU Y QUAN TRONG: khong duoc dung `"ph" in sentence.lower()`.
# Trong tieng Viet chuoi "ph" nam trong phan, phun, phat, phap, phong...
# nen gan nhu moi cau co so deu bi gan nham metric=ph. Tuong tu voi "ec".
# Vi vay cac ky hieu ngan (pH, EC) phai khop nguyen tu, con cac cum tu dai
# (do am, nhiet do...) thi khop chuoi con la du an toan.
#
# (?<!\w) va (?!\w) trong Python 3 hieu ca chu cai co dau tieng Viet.
KEYWORDS = {
    "do_am": [re.compile(r"độ ẩm|ẩm độ", re.IGNORECASE)],
    "nhiet_do": [re.compile(r"nhiệt độ", re.IGNORECASE)],
    "ph": [re.compile(r"(?<!\w)pH(?!\w)"),                      # phan biet hoa thuong: pH, khong phai "phan"
           re.compile(r"độ\s+pH(?!\w)", re.IGNORECASE)],
    "ec": [re.compile(r"(?<!\w)EC(?!\w)"),                      # chi khop EC viet hoa
           re.compile(r"độ dẫn điện", re.IGNORECASE)],
    "nang_suat": [re.compile(r"năng suất", re.IGNORECASE),
                  re.compile(r"tạ\s*/\s*ha|tấn\s*/\s*ha|kg\s*/\s*ha", re.IGNORECASE)],
}

NUMBER = re.compile(r"\d+([.,]\d+)?")
MAX_SENTENCE_LEN = 400


def sentences(text):
    for raw in re.split(r"(?<=[.!?;])\s+|\n", text):
        s = raw.strip()
        if s:
            yield s


def main():
    if not MANIFEST.exists():
        raise SystemExit(f"Chua co {MANIFEST}. Chay crawl.py truoc.")

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    out = []
    seen = set()
    sources_used = set()

    for rec in manifest["records"]:
        if rec.get("status") != "ok":
            continue
        path = TEXT / f"{rec['id']}.txt"
        if not path.exists():
            print(f"[!!] {rec['id']}: manifest ghi ok nhung thieu file {path}")
            continue
        text = path.read_text(encoding="utf-8")

        for idx, sent in enumerate(sentences(text)):
            if not NUMBER.search(sent):
                continue
            if len(sent) > MAX_SENTENCE_LEN:
                continue
            # Mot cau co the chua nhieu chi so ("nhiet do 25-30 do C, do am 80%"),
            # nen khong break sau metric dau tien.
            for metric, patterns in KEYWORDS.items():
                if not any(p.search(sent) for p in patterns):
                    continue
                key = (rec["id"], metric, sent)
                if key in seen:
                    continue
                seen.add(key)
                sources_used.add(rec["id"])
                out.append({
                    "source_id": rec["id"],
                    "crop": rec["crop"],
                    "region": rec["region"],
                    "publisher": rec["publisher"],
                    "url": rec["url"],
                    "metric": metric,
                    "sentence_index": idx,
                    "sentence": sent,
                    "verified": False,       # nguoi kiem duyet doi thanh true
                    "reviewer": None,
                    "note": None,
                })

    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    by_metric = {}
    for c in out:
        by_metric[c["metric"]] = by_metric.get(c["metric"], 0) + 1
    print(f"Tim duoc {len(out)} cau ung vien tu {len(sources_used)} nguon:")
    for m, n in sorted(by_metric.items()):
        print(f"  {m}: {n}")
    print(f"\nGhi ra {OUT}. Tat ca verified=false, can nguoi doc va duyet.")
    print("Chi nhung dong verified=true moi duoc nap vao vector DB.")


if __name__ == "__main__":
    main()
