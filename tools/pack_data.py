"""Packs the files inside the data of the finished game one by one (zstd), nothing is lost. Only for the EXE: APK, IPA and DMG are packed as
a whole already. Only the slim engine can read it, see tools/engine/packed_files.patch.

    python tools/pack_data.py game.pck packed.pck

A file stays as it is where packing gains next to nothing, and where the game jumps around in it (.pack). Needs the module zstandard, which
the folder of the engine has in its venv; that Python is called for it."""
import glob
import os
import struct
import subprocess
import sys

COMPRESSED = 1 << 16
ZSTD = 2 # Compression::MODE_ZSTD
ALIGN = 16
READER = b"open compressed pack-referenced file" # a message in every engine with the patch
LEAST = 0.98 # a packed file has to be smaller than this part of the plain one


def packed(program: str, data: str) -> str:
    """The path of the packed data, next to the plain one. It stays plain if this engine cannot read it or the module is missing."""
    import places
    with open(program, "rb") as file:
        if READER not in file.read():
            print("this engine cannot read packed files, the data stays plain")
            return data
    python = (glob.glob(f"{places.ENGINE}/venv/Scripts/python.exe") + glob.glob(f"{places.ENGINE}/venv/bin/python"))[:1]
    if not python:
        print("no venv of the engine, the data stays plain")
        return data
    subprocess.run([python[0], os.path.abspath(__file__), data, data + ".packed"], check=True)
    return data + ".packed"


def pack(plain: bytes) -> bytes:
    import zstandard
    coder = zstandard.ZstdCompressor(level=22, write_content_size=False, write_checksum=False)
    files_at, place = struct.unpack("<QQ", plain[24:40])
    if plain[:4] != b"GDPC" or struct.unpack("<I", plain[4:8])[0] != 4 or struct.unpack("<I", plain[20:24])[0] != 2:
        raise ValueError("another kind of data than this was written for")
    out, entries = bytearray(plain[:files_at]), bytearray(plain[place:place + 4])
    count = struct.unpack("<I", entries)[0]
    place += 4
    for _ in range(count):
        length = struct.unpack("<I", plain[place:place + 4])[0]
        name = plain[place:place + 4 + length]
        place += 4 + length
        at, size = struct.unpack("<QQ", plain[place:place + 16])
        md5, flags = plain[place + 16:place + 32], struct.unpack("<I", plain[place + 32:place + 36])[0]
        place += 36
        content = plain[files_at + at:files_at + at + size]
        if size and not flags and not name.rstrip(b"\0").endswith(b".pack"):
            small = coder.compress(content)
            whole = struct.pack("<IIII", ZSTD, size + 1, size, len(small)) + small # one block, see FileAccessCompressed
            if len(whole) < size * LEAST:
                content, flags = whole, COMPRESSED
        out += bytes(-len(out) % ALIGN)
        entries += name + struct.pack("<QQ", len(out) - files_at, size) + md5 + struct.pack("<I", flags)
        out += content
    out += bytes(-len(out) % ALIGN)
    out[32:40] = struct.pack("<Q", len(out))
    return bytes(out + entries)


if __name__ == "__main__":
    with open(sys.argv[1], "rb") as file:
        before = file.read()
    after = pack(before)
    with open(sys.argv[2], "wb") as file:
        file.write(after)
    print(f"data: {len(before) / 1e6:.1f} -> {len(after) / 1e6:.1f} MB")
