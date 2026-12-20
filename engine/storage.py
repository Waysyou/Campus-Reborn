"""Cache contracts shared by plain Python and Blender's Python."""
import contextlib
import hashlib
import json
import os
from pathlib import Path
import struct
import zlib


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024*1024), b""):
            h.update(chunk)
    return h.hexdigest()


def write_json(path, value):
    tmp = path.with_suffix(path.suffix+".part")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    tmp.replace(path)


@contextlib.contextmanager
def exclusive(folder):
    folder.mkdir(parents=True, exist_ok=True)
    with (folder/".campus.lock").open("a+b") as f:
        if f.tell() == 0:
            f.write(b"0")
            f.flush()
        f.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise ValueError(f"此目录有任务正在写入，请勿重复启动 {folder}") from exc
        yield


def bind(folder, manifest):
    """Use separate output directories for different revisions. Never reset a cache."""
    path = folder/"manifest.json"
    if path.is_file():
        if json.loads(path.read_text(encoding="utf-8")) != manifest:
            raise ValueError("工程、脚本、设备选项或画质有变，请用新的 --out 目录。已保留原文件")
    else:
        if any(p.name != ".campus.lock" for p in folder.iterdir()):
            raise ValueError("目录已有文件但没有本项目的清单，请指定新的 --out")
        write_json(path, manifest)


def valid_png(path, width, height):
    """Read every chunk, not just the magic number. Accept RGB and RGBA 8-bit PNG."""
    try:
        with Path(path).open("rb") as f:
            if f.read(8) != b"\x89PNG\r\n\x1a\n":
                return False
            size_seen = pixels = False
            while True:
                length, tag = struct.unpack(">I4s",f.read(8))
                if length > 128*1024*1024:
                    return False
                data = f.read(length)
                crc, = struct.unpack(">I",f.read(4))
                if len(data) != length or crc != zlib.crc32(data, zlib.crc32(tag)):
                    return False
                if not size_seen and tag != b'IHDR':
                    return False
                if tag == b'IHDR':
                    if size_seen or length != 13:
                        return False
                    w,h,bits,mode,compression,filters,interlace = struct.unpack(">IIBBBBB",data)
                    if (w,h) != (width,height) or bits != 8 or mode not in (2,6):
                        return False
                    if compression or filters or interlace:
                        return False
                    size_seen = True
                if tag == b'IDAT' and data:
                    pixels = True
                if tag == b'IEND':
                    return size_seen and pixels and not data and not f.read(1)
    except (OSError, struct.error):
        return False
