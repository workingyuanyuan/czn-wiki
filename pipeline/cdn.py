"""Read Chaos Zero Nightmare data tables from the game's download server.

Usage:
  python3 -I czn_cdn.py <build> manifest            # write cache/<pack>/files.txt
  python3 -I czn_cdn.py <build> get <name> [...]    # write cache/<pack>/<name>.json (rows)

<build> is the folder below /patch/, e.g. 1.0.85302/5P340UKEBKQV/pack-166-a248701680af.
The format (manifest, chunks, zstd, XOR key, PLPcK tables) is described in
rcdailey/chaos-zero-nightmare docs/game-data-investigation.md; the key is from cznrip (MIT).
"""

import json
import struct
import sys
import time
import urllib.request
from compression import zstd
from pathlib import Path

HOST = "https://czn-live-down.game.playstove.com/patch/"
UA = "Yuna WebSocket/0.1 Supercreative inc."
KEY = bytes.fromhex(
    "91AE4ED4644F585162EC1BD5EF24ADDBAF838242AEF51E97804B134FFD8CE5BB"
    "4F6E3E6451147CDF56C318E5E964C999C0D95CC860822E6B418BE465D79A036D"
    "BF67AB3DA72AB1023A4561F444E5CE858D23EA10FEB4899151AD7E43FF3E2419"
    "A97B4DD3AF4EF5C829E5AF4ACE9436F6B6B6382E9DFD26642099011A4899089C"
    "9D4B9F80BBB00A4CC73255CE1F78646E91C9C12313F5D840DC51457010D37D19"
    "615BB69888B42B19E749F993C00337E9332F89B320C173A5653848788798A771"
    "739E72DBC84C7946597149BDDAE4E3BD1A17856C85A555CFA24F6352D005933B"
    "50042BE0BA4C708DE8EBB52059B2059C9BFE90D8923DF74B43911BBC00BB6BFA"
)
CACHE = Path(__file__).resolve().parent.parent / "cache" / "cdn"


def fetch(url, start=None, end=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    if start is not None:
        req.add_header("Range", f"bytes={start}-{end - 1}")
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception:
            if attempt == 2:
                raise
            time.sleep(2)


def unzstd(b):
    if len(b) > 4 and 0x25 <= b[0] <= 0x27 and b[1:4] == b"\xb5\x2f\xfd":
        b = b"\x28" + b[1:]
    return zstd.decompress(b)


def cstr(d, at):
    return d[at:d.index(b"\0", at)].decode()


def parse_manifest(d):
    _, _, _, nchunk, nfile, _, strs, strsz, ctab, ftab, _ = struct.unpack_from("<4sIIIIIQQQQQ", d)
    groups = {}
    at = strs + strsz
    if d[at:at + 4] == b"GRPS":
        (n,) = struct.unpack_from("<I", d, at + 4)
        names = at + 16 + 24 * n
        for i in range(n):
            idx, off = struct.unpack_from("<HxxI", d, at + 16 + 24 * i)
            groups[idx] = cstr(d, names + off)
    groups[0xFFFF] = "hotfix"
    members = {}
    for i in range(nchunk):
        cid, grp, _, size, _, _ = struct.unpack_from("<IHHQQQ", d, ctab + 32 * i)
        members.setdefault(grp, []).append((cid, size))
    chunks = {}
    for grp, lst in members.items():
        if grp not in groups:
            continue
        pos, out = 0, []
        for cid, size in sorted(lst):
            nm = f"hotfix_{cid:04d}.ssrc" if grp == 0xFFFF else f"{groups[grp]}_b{cid:02d}_0.ssrc"
            out.append((nm, pos, size))
            pos += size
        chunks[groups[grp]] = out
    files = {}
    for i in range(nfile):
        a = ftab + 40 * i
        _, _, off, stored, _, _, name, comp, _, grp, flags = struct.unpack_from("<IIQIIIIBBHI", d, a)
        if flags & 1:
            continue
        files[cstr(d, strs + name).lstrip("/")] = (groups.get(grp, ""), off, stored, bool(comp), d[a:a + 40].hex())
    return files, chunks


def xor(b, rot):
    k = (KEY[rot:] + KEY[:rot]) * (len(b) // len(KEY) + 1)
    return (int.from_bytes(b) ^ int.from_bytes(k[:len(b)])).to_bytes(len(b))


def ptr(d, at):
    return (d[at] << 32) | struct.unpack_from("<I", d, at + 1)[0]


def read_table(b):
    rot = next(r for r in range(256) if xor(b[:5], r) == b"PLPcK")
    d = xor(b, rot)
    (nb,) = struct.unpack_from("<I", d, 21)
    table = ptr(d, 25) + 5
    ent = {}
    for i in range(nb):
        at = ptr(d, table + 5 * i)
        while at:
            ln = d[at + 5]
            (sz,) = struct.unpack_from("<I", d, at + 6)
            ent[d[at + 15:at + 15 + ln].decode()] = d[at + 15 + ln:at + 15 + ln + sz]
            at = ptr(d, at + 10)
    (rows,) = struct.unpack_from("<I", ent["\trows"])
    (cols,) = struct.unpack_from("<I", ent["\tcols"])
    names = [ent[f"\t{c}"].rstrip(b"\0").decode() for c in range(cols)]
    out = []
    for r in range(rows):
        vals = ent[ent[f"\t\t{r}"].rstrip(b"\0").decode()].split(b"\0")
        out.append(dict(zip(names, (v.decode() for v in vals))))
    return out


def load(build):
    base = HOST + build + "/main/"
    cache = CACHE / build.replace("/", "_")
    cache.mkdir(parents=True, exist_ok=True)
    mf = cache / "manifest.ssra"
    if not mf.exists():
        mf.write_bytes(unzstd(fetch(base + "manifest.ssra.zst")))
    files, chunks = parse_manifest(mf.read_bytes())
    return base, cache, files, chunks


def get(base, files, chunks, name):
    grp, off, stored, comp, _ = files[name]
    data, end = bytearray(), off + stored
    for nm, start, size in chunks.get(grp, []):
        lo, hi = max(off, start), min(end, start + size)
        if lo < hi:
            data += fetch(base + "chunks/" + nm, lo - start, hi - start)
    assert len(data) == stored, (name, len(data), stored)
    data = unzstd(bytes(data)) if comp else bytes(data)
    return read_table(data)


def main():
    build, cmd, *names = sys.argv[1:]
    base, cache, files, chunks = load(build)
    if cmd == "manifest":
        (cache / "files.txt").write_text("\n".join(sorted(files)) + "\n")
        print(len(files), "files")
    elif cmd == "get":
        for n in names:
            rows = get(base, files, chunks, n)
            p = cache / (n.replace("/", "__") + ".json")
            p.write_text(json.dumps(rows, ensure_ascii=False, indent=0))
            print(n, len(rows), "rows ->", p.name)


if __name__ == "__main__":
    main()
