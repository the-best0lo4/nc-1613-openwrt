#!/usr/bin/env python3
import sys
import struct
import zlib
import pathlib

p = pathlib.Path(sys.argv[1])
b = p.read_bytes()
if len(b) < 64:
    raise SystemExit("ERROR: image too small")

footer = b[-60:]
if footer[:4] != b"ZNBG":
    raise SystemExit("ERROR: ZNBG footer missing")

device_id = struct.unpack("<I", footer[4:8])[0]
version = footer[8:56].split(bytes((0,)), 1)[0].decode("ascii", "replace")
stored_crc = struct.unpack("<I", footer[56:60])[0]
actual_crc = zlib.crc32(b[:-60]) ^ 0xffffffff

print(f"file={p.name} size={len(b)}")
print(f"device_id=0x{device_id:08x} version={version}")
print(f"crc_stored=0x{stored_crc:08x} crc_actual=0x{actual_crc:08x}")

if device_id != 0x00c01613:
    raise SystemExit("ERROR: wrong NC-1613 device ID")
if not version.startswith("NC-1613"):
    raise SystemExit("ERROR: wrong model string")
if stored_crc != actual_crc:
    raise SystemExit("ERROR: CRC mismatch")

print("NC-1613 footer checks passed. This does NOT validate bootloader acceptance or board hardware.")
