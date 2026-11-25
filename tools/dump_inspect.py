#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dump_inspect.py - Metin2 TR metin2client.exe bellek dokumu inceleme araci.

Bagimlilik yoktur; yalnizca Python 3.8+ standard kutuphanesi kullanilir.

Dokum, duz bir bellek goruntusudur: DOSYA OFFSETI == RVA.
Bu yuzden bir bolumun icerigine su sekilde erisilir:
    data[rva : rva + vsize]

Kullanim:
    python tools/dump_inspect.py info
    python tools/dump_inspect.py sections
    python tools/dump_inspect.py hexdump --rva 0x02958000 --size 64
    python tools/dump_inspect.py search "8B 05 ?? ?? ?? ??" --limit 20
    python tools/dump_inspect.py search "8B 05" --section .text --limit 10
    python tools/dump_inspect.py extract --section .text --out text.bin
    python tools/dump_inspect.py sha256
"""

import argparse
import hashlib
import json
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DEFAULT_DUMP = os.path.join(ROOT, "dump", "metin2client.exe.unpacked.bin")
DEFAULT_MANIFEST = os.path.join(ROOT, "dump", "metin2client.exe.unpacked.manifest.json")

NUL = bytes([0])
UNITS = ("B", "KiB", "MiB", "GiB")


def human(size):
    value = float(size)
    index = 0
    while value >= 1024.0 and index < len(UNITS) - 1:
        value /= 1024.0
        index += 1
    if index == 0:
        return "%d B" % size
    return "%.1f %s" % (value, UNITS[index])


def load_manifest(path):
    with open(path, "r", encoding="utf-8-sig") as handle:
        return json.load(handle)


def parse_pe(data):
    """Bellek goruntusunun PE basligini ayristirir (dosya offseti == RVA)."""
    if data[0:2] != b"MZ":
        return None
    pe_off = struct.unpack_from("<I", data, 0x3C)[0]
    if data[pe_off:pe_off + 4] != bytes([0x50, 0x45, 0x00, 0x00]):
        return None
    coff = pe_off + 4
    machine, nsec, timestamp, _sym, _nsym, opt_size, chars = struct.unpack_from("<HHIIIHH", data, coff)
    opt = coff + 20
    magic = struct.unpack_from("<H", data, opt)[0]
    plus = magic == 0x20B
    if plus:
        image_base = struct.unpack_from("<Q", data, opt + 24)[0]
        entry = struct.unpack_from("<I", data, opt + 16)[0]
        size_of_image = struct.unpack_from("<I", data, opt + 56)[0]
        size_of_headers = struct.unpack_from("<I", data, opt + 60)[0]
        subsystem = struct.unpack_from("<H", data, opt + 68)[0]
        dll_chars = struct.unpack_from("<H", data, opt + 70)[0]
        dd_off = 112
    else:
        image_base = struct.unpack_from("<I", data, opt + 28)[0]
        entry = struct.unpack_from("<I", data, opt + 16)[0]
        size_of_image = struct.unpack_from("<I", data, opt + 56)[0]
        size_of_headers = struct.unpack_from("<I", data, opt + 60)[0]
        subsystem = struct.unpack_from("<H", data, opt + 68)[0]
        dll_chars = struct.unpack_from("<H", data, opt + 70)[0]
        dd_off = 96
    sections = []
    table = opt + opt_size
    for index in range(nsec):
        base = table + index * 40
        if base + 40 > len(data):
            break
        name = data[base:base + 8].rstrip(NUL).decode("latin-1")
        vsize, va, rsize, rptr = struct.unpack_from("<IIII", data, base + 8)
        flags = struct.unpack_from("<I", data, base + 36)[0]
        sections.append({
            "name": name, "rva": va, "vsize": vsize,
            "rawptr": rptr, "rawsize": rsize, "flags": flags,
        })
    dd_names = ("Export", "Import", "Resource", "Exception", "Certificate",
                "BaseReloc", "Debug", "Architecture", "GlobalPtr", "TLS",
                "LoadConfig", "BoundImport", "IAT", "DelayImport", "CLR", "Reserved")
    data_dirs = []
    for index, label in enumerate(dd_names):
        rva, size = struct.unpack_from("<II", data, opt + dd_off + index * 8)
        if rva or size:
            data_dirs.append((label, rva, size))
    return {
        "machine": machine, "sections": sections, "entry": entry,
        "image_base": image_base, "size_of_image": size_of_image,
        "size_of_headers": size_of_headers, "timestamp": timestamp,
        "subsystem": subsystem, "dll_chars": dll_chars,
        "characteristics": chars, "data_dirs": data_dirs, "pe32plus": plus,
    }


def build_regex(pattern):
    tokens = [t for t in re.split(r"[\s,]+", pattern.strip()) if t]
    if not tokens:
        raise ValueError("bos desen")
    out = b""
    for token in tokens:
        if "?" in token or token == "*":
            out += b"."
        else:
            raw = bytes.fromhex(token)
            if len(raw) != 1:
                raise ValueError("desen bayt gruplari tek bayt olmali: %s" % token)
            out += re.escape(raw)
    return re.compile(out, re.DOTALL)


def hexdump(data, base):
    lines = []
    for offset in range(0, len(data), 16):
        chunk = data[offset:offset + 16]
        hex_part = " ".join("%02X" % b for b in chunk)
        ascii_part = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        lines.append("%08X  %-47s  |%s|" % (base + offset, hex_part, ascii_part))
    return "\n".join(lines)


def cmd_info(args, data, manifest):
    pe = parse_pe(data)
    print("Dosya          :", args.dump)
    print("Boyut          :", len(data), "bayt (%s)" % human(len(data)))
    digest = hashlib.sha256(data).hexdigest()
    print("SHA-256        :", digest)
    if manifest:
        print("Manifest SHA   :", manifest.get("sha256"))
        match = "ESIT" if manifest.get("sha256") == digest else "FARKLI"
        print("Dogrulama      :", match)
        print("Build etiketi  :", manifest.get("buildTag"))
        print("ImageBase      :", manifest.get("imageBase"))
        print("EntryRva       :", manifest.get("entryRva"))
        print("Okunamayan bayt:", manifest.get("unreadableBytes"))
    if pe:
        print("PE32+          :", pe["pe32plus"])
        print("Machine        : 0x%04X" % pe["machine"])
        print("TimeDateStamp  : 0x%08X" % pe["timestamp"])
        print("SizeOfImage    :", pe["size_of_image"])
        print("SizeOfHeaders  :", pe["size_of_headers"])
        print("DllCharacters  : 0x%04X" % pe["dll_chars"])
        print("Veri dizinleri :")
        for label, rva, size in pe["data_dirs"]:
            print("   %-12s rva=0x%08X size=%d" % (label, rva, size))
    return 0


def cmd_sections(args, data, manifest):
    pe = parse_pe(data)
    rows = pe["sections"] if pe else []
    print("%-10s %-12s %-12s %-12s %-12s %-10s" % ("bolum", "rva", "vsize", "rawptr", "rawsize", "bayt"))
    for sec in rows:
        print("%-10s 0x%08X 0x%08X 0x%08X 0x%08X %-10s" % (
            sec["name"], sec["rva"], sec["vsize"], sec["rawptr"], sec["rawsize"],
            human(sec["vsize"])))
    if manifest:
        print()
        print("Manifest bolum tablosu:")
        for sec in manifest.get("sections", []):
            print("   %-10s %s" % (sec.get("name"), sec.get("rva")))
    return 0


def cmd_hexdump(args, data, manifest):
    start = int(args.rva, 0)
    size = args.size
    if start < 0 or start >= len(data):
        print("RVA dosya disinda: 0x%X" % start, file=sys.stderr)
        return 2
    chunk = data[start:start + size]
    print(hexdump(chunk, start))
    return 0


def cmd_search(args, data, manifest):
    rx = build_regex(args.pattern)
    base = 0
    end = len(data)
    if args.section:
        found = None
        for sec in (parse_pe(data) or {}).get("sections", []):
            if sec["name"] == args.section:
                found = sec
                break
        if found is None:
            print("bolum bulunamadi:", args.section, file=sys.stderr)
            return 2
        base = found["rva"]
        end = min(base + max(found["vsize"], 1), len(data))
        data = data[base:end]
    count = 0
    for match in rx.finditer(data):
        offset = base + match.start()
        print("0x%08X  (%s)" % (offset, args.pattern))
        count += 1
        if args.limit and count >= args.limit:
            break
    print("bulunan:", count)
    return 0


def cmd_extract(args, data, manifest):
    sec = None
    for item in (parse_pe(data) or {}).get("sections", []):
        if item["name"] == args.section:
            sec = item
            break
    if sec is None:
        print("bolum bulunamadi:", args.section, file=sys.stderr)
        return 2
    start = sec["rva"]
    chunk = data[start:start + sec["vsize"]]
    with open(args.out, "wb") as handle:
        handle.write(chunk)
    print("yazildi:", args.out, len(chunk), "bayt (%s)" % human(len(chunk)))
    return 0


def cmd_sha256(args, data, manifest):
    digest = hashlib.sha256(data).hexdigest()
    print(digest, " ", os.path.basename(args.dump), sep="")
    if manifest:
        print("manifest:", manifest.get("sha256"))
        print("sonuc:", "ESIT" if manifest.get("sha256") == digest else "FARKLI")
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="Metin2 TR bellek dokumu inceleme araci (dump offseti == RVA)")
    parser.add_argument("--dump", default=DEFAULT_DUMP, help="dump dosyasi")
    parser.add_argument("--manifest", default=DEFAULT_MANIFEST, help="manifest dosyasi")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("info", help="genel bilgi")
    sub.add_parser("sections", help="bolum tablosu")

    p_hex = sub.add_parser("hexdump", help="belirtilen RVA icerigini hex goster")
    p_hex.add_argument("--rva", required=True)
    p_hex.add_argument("--size", type=int, default=64)

    p_search = sub.add_parser("search", help="desen ara (bayt gruplari, ? joker)")
    p_search.add_argument("pattern")
    p_search.add_argument("--section", default=None)
    p_search.add_argument("--limit", type=int, default=50)

    p_extract = sub.add_parser("extract", help="bolumu dosyaya yaz")
    p_extract.add_argument("--section", required=True)
    p_extract.add_argument("--out", required=True)

    sub.add_parser("sha256", help="sha256 hesapla ve dogrula")

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        return 1
    if not os.path.isfile(args.dump):
        print("dump bulunamadi:", args.dump, file=sys.stderr)
        return 2
    manifest = None
    if os.path.isfile(args.manifest):
        try:
            manifest = load_manifest(args.manifest)
        except Exception as exc:
            print("manifest okunamadi:", exc, file=sys.stderr)
    with open(args.dump, "rb") as handle:
        data = handle.read()
    handlers = {
        "info": cmd_info,
        "sections": cmd_sections,
        "hexdump": cmd_hexdump,
        "search": cmd_search,
        "extract": cmd_extract,
        "sha256": cmd_sha256,
    }
    return handlers[args.command](args, data, manifest)


if __name__ == "__main__":
    sys.exit(main())
