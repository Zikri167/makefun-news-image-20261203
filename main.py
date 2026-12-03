#!/usr/bin/env python3
"""Validate the entry.png beside this file and copy it to /output/entry.png.

Standard library only. The PNG is checked chunk by chunk (signature,
IHDR limits, per-chunk CRC, a terminating IEND with no trailing bytes)
in a streaming pass, then copied atomically: write to a temp file in
the output directory, fsync, and rename over the destination. Running
it twice produces byte-identical output because the copy is exact.
"""

import os
import struct
import sys
import zlib

MAX_BYTES = 1048576
MAX_DIM = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
CHUNK_READ = 65536


class PictureError(Exception):
    pass


def read_exact(f, n, what):
    data = f.read(n)
    if len(data) != n:
        raise PictureError("truncated %s" % what)
    return data


def validate_png(path):
    """Stream the file once, checking size, signature, IHDR and CRCs."""
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise PictureError("entry.png is %d bytes (max %d)" % (size, MAX_BYTES))
    if size < len(PNG_SIGNATURE) + 8:
        raise PictureError("entry.png is too small to be a PNG")

    with open(path, "rb") as f:
        if read_exact(f, 8, "signature") != PNG_SIGNATURE:
            raise PictureError("entry.png does not start with the PNG signature")

        seen_ihdr = False
        seen_idat = False
        seen_iend = False
        first = True
        while True:
            header = f.read(8)
            if len(header) == 0:
                break
            if len(header) != 8:
                raise PictureError("truncated chunk header")
            length, ctype = struct.unpack(">I4s", header)
            if length > MAX_BYTES:
                raise PictureError("chunk %r is implausibly large" % ctype)
            crc = zlib.crc32(ctype)
            remaining = length
            ihdr = b""
            while remaining > 0:
                piece = f.read(min(CHUNK_READ, remaining))
                if not piece:
                    raise PictureError("truncated chunk %r" % ctype)
                crc = zlib.crc32(piece, crc)
                if ctype == b"IHDR" and len(ihdr) < 13:
                    ihdr += piece[: 13 - len(ihdr)]
                remaining -= len(piece)
            stored = struct.unpack(">I", read_exact(f, 4, "chunk CRC"))[0]
            if (crc & 0xFFFFFFFF) != stored:
                raise PictureError("CRC mismatch in chunk %r" % ctype)

            if first and ctype != b"IHDR":
                raise PictureError("first PNG chunk is not IHDR")
            first = False
            if ctype == b"IDAT":
                seen_idat = True
            if ctype == b"IHDR":
                if seen_ihdr:
                    raise PictureError("duplicate IHDR chunk")
                seen_ihdr = True
                if length != 13 or len(ihdr) < 13:
                    raise PictureError("IHDR chunk is not 13 bytes")
                width, height = struct.unpack(">II", ihdr[:8])
                if not (1 <= width <= MAX_DIM and 1 <= height <= MAX_DIM):
                    raise PictureError(
                        "entry.png is %dx%d pixels (max %dx%d)"
                        % (width, height, MAX_DIM, MAX_DIM)
                    )
            if ctype == b"IEND":
                if length != 0:
                    raise PictureError("IEND chunk is not empty")
                seen_iend = True
                if f.read(1):
                    raise PictureError("trailing bytes after IEND")
                break

    if not seen_ihdr:
        raise PictureError("PNG has no IHDR chunk")
    if not seen_idat:
        raise PictureError("PNG has no IDAT chunk")
    if not seen_iend:
        raise PictureError("PNG has no IEND chunk")


def copy_atomically(src, dst_dir):
    os.makedirs(dst_dir, exist_ok=True)
    dst = os.path.join(dst_dir, "entry.png")
    tmp = os.path.join(dst_dir, ".entry.png.tmp")
    with open(src, "rb") as fin, open(tmp, "wb") as fout:
        while True:
            block = fin.read(CHUNK_READ)
            if not block:
                break
            fout.write(block)
        fout.flush()
        os.fsync(fout.fileno())
    os.replace(tmp, dst)
    return dst


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        validate_png(src)
    except (PictureError, OSError) as exc:
        print("main.py: %s" % exc, file=sys.stderr)
        return 1
    copy_atomically(src, out_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
