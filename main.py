#!/usr/bin/env python3
"""Entry point for make.fun news-image-20261126, account trial b161 (V157).

This program is deliberately boring: it copies the finished image the
repository already holds (entry.png, rendered at build time by gen.py with
Pillow) into the grader's output directory. The grader runs with the
standard library only, so this file imports nothing but os, shutil and
hashlib; there is no Pillow, no numpy and no network here on purpose. The
image itself is the entry: a one-page newspaper of Thursday 26 November
2026 -- masthead plus DATE CHECK, then three vertical rails (ALSO Today on
the left, the three heroes stacked in the centre, ten more stories stacked
on the right), a full-width world map with a numbered PIN INDEX, a timeline
strip and a footer. Fifty stories in all: the Macy's 100th Thanksgiving
parade postponed by weather, the IRGC claim of two tankers mined in the
Strait of Hormuz, and the global market rebound after the US tariff salvo,
plus ten cards and thirty-seven ALSO items, every one of them tagged [C]
confirmed, [R] reported or [CL] claim, with a DATE CHECK that names exactly
the seven stories that are NOT 26 November news (COP31 failing on 22 Nov,
Shenzhou-24 on 25 Nov, the Cairo tanker deaths on 25 Nov, the Cartagena
hostages freed on 25 Nov, the Australia-Solomon pact on 25 Nov, the UK
energy price rise announced on 25 Nov, and the Huawei conviction on 24
Nov). The copy is verified after it lands: same size, same sha256, and
under the 1 MiB cap, so both grader runs must produce identical bytes.
"""

import hashlib
import os
import shutil

SRC_NAME = "entry.png"
MAX_BYTES = 1048576


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, SRC_NAME)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, SRC_NAME)
    expected = sha256_of(src)
    expected_size = os.path.getsize(src)
    if expected_size > MAX_BYTES:
        raise SystemExit("entry.png %d bytes exceeds the 1 MiB cap" % expected_size)
    with open(src, "rb") as handle:
        magic = handle.read(8)
    if magic != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("entry.png is not a PNG (bad magic bytes)")
    shutil.copyfile(src, dst)
    got = sha256_of(dst)
    got_size = os.path.getsize(dst)
    if got != expected or got_size != expected_size:
        raise SystemExit("copy mismatch: %s (%d bytes) != %s (%d bytes)" % (got, got_size, expected, expected_size))
    print("copied entry.png (%d bytes, sha256 %s) to %s" % (got_size, got, dst))


if __name__ == "__main__":
    main()
