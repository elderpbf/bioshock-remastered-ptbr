"""Read and write BioShock's Localized*.lbf bundles.

Layout, repeated to the end of the file: [u8 name length in chars][UTF-16LE name, NUL-terminated]
[u32 data size in bytes][data]. Each data block is one .int file (ANSI or UTF-16 with BOM).
"""
import struct


def read(path):
    d = open(path, "rb").read()
    out, o = [], 0
    while o < len(d):
        n = d[o]
        name = d[o + 1:o + 1 + 2 * n].decode("utf-16le").rstrip("\0")
        o += 1 + 2 * n
        size = struct.unpack_from("<I", d, o)[0]
        o += 4
        out.append((name, d[o:o + size]))
        o += size
    return out


def write(path, entries):
    buf = bytearray()
    for name, data in entries:
        z = name + "\0"
        buf += bytes([len(z)]) + z.encode("utf-16le") + struct.pack("<I", len(data)) + data
    open(path, "wb").write(buf)


def decode(data):
    if data[:2] == b"\xff\xfe":
        return data[2:].decode("utf-16le")
    return data.decode("cp1252")
