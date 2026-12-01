#!/usr/bin/env python3
"""Let the prebuilt kernel's AW8697 driver accept the HyperOS haptic DT.

Xiaomi.eu HyperOS 1.0 (A13) ships a dtbo whose aw8697 node has
vib_effect_max = 193 but only 175 vib_rtp_time entries. The prebuilt
kernel's aw8697_parse_dt_common() rejects that (effect_max >= count) with
-EINVAL, so the vibrator never probes when this recovery is fastboot-booted
on HyperOS. The stock HyperOS kernel has no such check.

This rewrites the check to clamp instead:
    effect_max = min(effect_max, rtp_time_count - 1)
and drops the effect_id_boundary > effect_max check (10 <= 174 on alioth).

Only for prebuilt/Image with
SHA256 1b5e88a9... (4.19.325-cip136-st20-perf-ga67e83add1fa); refuses
anything else. Usage: patch-aw8697-kernel.py <Image or boot.img> [offset]
(offset of the kernel inside the file: 0 for Image, 4096 for boot.img v3)
"""
import sys

FUNC_OFF = 0xc7ed3c  # inside aw8697_parse_dt_common (+0x224)
ORIG = bytes.fromhex(
    "687a5bb9"  # ldr  w8, [x19,#0x1b78]   effect_max
    "698a5bb9"  # ldr  w9, [x19,#0x1b88]   rtp_time_count
    "1f01096b"  # cmp  w8, w9
    "22fbff54"  # b.hs -EINVAL
    "696a75b8"  # ldr  w9, [x19,x21]       effect_id_boundary
    "3f01086b"  # cmp  w9, w8
    "c8faff54"  # b.hi -EINVAL
)
NEW = bytes.fromhex(
    "687a5bb9"  # ldr  w8, [x19,#0x1b78]
    "698a5bb9"  # ldr  w9, [x19,#0x1b88]
    "29050051"  # sub  w9, w9, #1
    "1f01096b"  # cmp  w8, w9
    "0891891a"  # csel w8, w8, w9, ls
    "687a1bb9"  # str  w8, [x19,#0x1b78]
    "1f2003d5"  # nop
)

path = sys.argv[1]
base = int(sys.argv[2], 0) if len(sys.argv) > 2 else 0
data = bytearray(open(path, "rb").read())
at = base + FUNC_OFF
cur = bytes(data[at:at + len(ORIG)])
if cur == NEW:
    print(f"{path}: already patched")
    sys.exit(0)
if cur != ORIG:
    sys.exit(f"{path}: unexpected bytes at {at:#x}: {cur.hex()} (wrong kernel?)")
data[at:at + len(NEW)] = NEW
open(path, "wb").write(data)
print(f"{path}: aw8697 effect_max check patched at {at:#x}")
