#!/usr/bin/env python3
"""List or extract a Total War PFH5 pack without RPFM (read-only).
    python unpack_pfh.py <pack> list [regex]
    python unpack_pfh.py <pack> get <out dir> [regex]
Compressed files (first 4 bytes = uncompressed size) are written decompressed for lzma / lz4 / zstd when the
module is there, else raw with '.compressed' added."""
import os
import re
import struct
import sys


def index(data):
    assert data[:4] in (b"PFH5", b"PFH6"), data[:4]
    flags, n_dep, dep_len, n_files, idx_len = struct.unpack_from("<5I", data, 4)
    stamp = 4 if True else 0
    pos = 24 + stamp
    if data[:4] == b"PFH6":
        pos = 24 + 4 + 280
    if flags & 0x100:   # extended header
        pos += 20
    deps = data[pos:pos + dep_len]
    pos += dep_len
    end = pos + idx_len
    has_ts = bool(flags & 0x40)
    out = []
    while pos < end:
        size = struct.unpack_from("<I", data, pos)[0]
        pos += 4
        if has_ts:
            pos += 4
        comp = data[pos]
        pos += 1
        z = data.index(b"\0", pos)
        name = data[pos:z].decode("utf-8", "replace")
        pos = z + 1
        out.append([name, size, comp])
    for e in out:
        e.append(pos)
        pos += e[1]
    return deps, out


def decompress(raw):
    want = struct.unpack_from("<I", raw, 0)[0]
    body = raw[4:]
    if body[:4] == b"\x28\xb5\x2f\xfd":
        import zstandard
        return zstandard.ZstdDecompressor().decompress(body, max_output_size=want)
    if body[:4] == b"\x04\x22\x4d\x18":
        import lz4.frame
        return lz4.frame.decompress(body)
    import lzma
    hdr = body[:5] + struct.pack("<Q", want)
    return lzma.LZMADecompressor(format=lzma.FORMAT_ALONE).decompress(hdr + body[5:])


def main():
    pack, mode = sys.argv[1], sys.argv[2]
    data = open(pack, "rb").read()
    deps, files = index(data)
    if deps:
        print("DEPENDS ON:", [d.decode("utf-8", "replace") for d in deps.split(b"\0") if d])
    rx = re.compile(sys.argv[-1] if (mode == "list" and len(sys.argv) > 3) or (mode == "get" and len(sys.argv) > 4) else ".", re.I)
    for name, size, comp, off in files:
        if not rx.search(name):
            continue
        print("%9d %s %s" % (size, "C" if comp else " ", name))
        if mode == "get":
            safe = os.path.normpath(name.replace("\\", "/"))
            assert not os.path.isabs(safe) and not safe.startswith(".."), name
            dst = os.path.join(sys.argv[3], safe)
            os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
            raw = data[off:off + size]
            if comp:
                try:
                    raw = decompress(raw)
                except Exception as e:  # noqa: BLE001
                    print("      could not decompress:", e)
                    dst += ".compressed"
            open(dst, "wb").write(raw)


if __name__ == "__main__":
    main()
