# 🧠 Metin2 TR — `metin2client.exe` Memory Dump (RAM Dump)

**A working-set memory image of the GameForge TR Metin2 game client — public, SHA-256 verifiable and up to date (10.12.2026).**

[![Dump date](https://img.shields.io/badge/dump-10.12.2026-0b7286)](dump/metin2client.exe.unpacked.bin)
[![Build](https://img.shields.io/badge/build-metin2client.exe%406b120e7c-3b82f6)](dump/metin2client.exe.unpacked.manifest.json)
[![SHA-256](https://img.shields.io/badge/sha256-verified-2ea44f)](SHA256SUMS.txt)

> [!IMPORTANT]
> **The data is current.** The dump was captured **on 10 December 2026** while the client was running, with the **VMProtect layer already unpacked in memory**.
>
> - Build tag: `metin2client.exe@6b120e7c` · PE timestamp **2026-12-04 00:51:08 UTC** (MSVC 14.28)
> - Captured 6 days after that build → it reflects the client's current version
> - **Unreadable bytes: 0** (the capture is complete)
> - Verify with `SHA256SUMS.txt`

## Contents

| File | Size | Description |
|---|---:|---|
| `dump/metin2client.exe.unpacked.bin` | 77,639,680 B (74.0 MiB) | **Flat memory image** — file offset == RVA |
| `dump/metin2client.exe.unpacked.manifest.json` | 12,047 B | Section map, build tag, SHA-256 |
| `tools/dump_inspect.py` | ~9 KB | Dependency-free Python 3 inspector |
| `SHA256SUMS.txt` | 102 B | Checksum list |

## Key facts

| Field | Value |
|---|---|
| Format | Flat memory image — **file offset == RVA** (file size == SizeOfImage) |
| PE header | At offset `0x0` (MZ / PE\0\0, PE32, x86) |
| Packer | **VMProtect**, unpacked in memory at capture time |
| ImageBase | `0x00350000` |
| EntryPoint RVA | `0x035E0F52` (inside **.vmp3**) |
| TimeDateStamp | `0x6B120E7C` → 2026-12-04 00:51:08 UTC |
| DllCharacteristics | `0x8140` (ASLR + DEP + TERMINAL_SERVER_AWARE) |

### Sections

| Section | RVA | VirtualSize | Flags |
|---|---|---:|---|
| `.text` | 0x00001000 | 43,345,290 | code (RX) |
| `.rdata` | 0x02958000 | 1,561,038 | read-only data |
| `.data` | 0x02AD6000 | 5,046,396 | R/W data |
| `.data1` | 0x02FA7000 | 2,272 | R/W data |
| `.vmp1` | 0x02FA8000 | 50,294 | VMProtect data |
| `.vmp0` | 0x02FB5000 | 4,004,736 | VMProtect |
| `.cb_s` | 0x03387000 | 204 | code |
| `.cb_t` | 0x03388000 | 8 | code |
| `.vmp2` | 0x03389000 | 2,427,861 | VMProtect code (RX) |
| `.vmp3` | 0x035DA000 | 21,155,072 | VMProtect code (RX) |
| `.reloc` | 0x04A07000 | 1,524 | relocations |
| `.rsrc` | 0x04A08000 | 9,114 | resources |

### Notable imports

| DLL | Count | Note |
|---|---:|---|
| `python27.dll` | 196 | **Embedded Python 2.7** |
| `granny2.dll` | 56 | 3D engine |
| `mss32.dll` | 52 | audio |
| `libcef.dll` | 27 | embedded Chromium UI |
| `DecryptionModule.dll` | 12 | resource decryption (`InitSecurity`, `GetKeyFromFile`) |
| `psw_tnt.dll` | 6 | protection / anti-cheat module |
| `imagehlp.dll` | 3 | `StackWalk`, `EnumerateLoadedModules` |

## Usage

~~~bash
python tools/dump_inspect.py info
python tools/dump_inspect.py sections
python tools/dump_inspect.py hexdump --rva 0x02958000 --size 64
python tools/dump_inspect.py search "8B 05 ?? ?? ?? ??" --limit 20
python tools/dump_inspect.py extract --section .text --out text.bin
python tools/dump_inspect.py sha256
~~~

In IDA Pro load it as a **Raw binary** with load address `0x00350000` (little endian); in Ghidra use **Import File → Raw Binary** with the same base address. Note that the PE header's `PointerToRawData` values describe the original packed EXE layout and are meaningless for this flat image — **file offset equals RVA**.

## Notes

1. This is a **live** capture: globals hold their values at capture time, not their initial values.
2. Part of the code remains virtualized by VMProtect (`.vmp0` / `.vmp2` / `.vmp3`).
3. Only the `metin2client.exe` module is included; helper modules such as `libcef.dll` are **not** in this file.
4. The manifest records `capturedUtc` and `pid` (7740); the build date is derived from the PE timestamp (2026-12-04 00:51:08 UTC).

## License

Tools are MIT licensed. The raw dump belongs to the respective copyright holders and is published for educational / reverse-engineering research only. The full Turkish README contains the complete section table, data directories and legal notes.

---

<div align="center">
<sub>Metin2 TR memory dump · public release · 2026-12-10 · SHA-256 verified</sub>
</div>
