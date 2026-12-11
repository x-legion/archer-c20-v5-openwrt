#!/usr/bin/env python3
"""Verify tp_recovery.bin layout for TP-Link Archer C20 v5 (ramips/mt76x8, 8M split-uboot).

Flash layout (from mt7628an_tplink_8m-split-uboot.dtsi):
  0x000000 - 0x030000  factory-uboot (192 KiB)
  0x030000 - 0x050000  boot / U-Boot (128 KiB)
  0x050000 - 0x7c0000  firmware (tp-link header + kernel + rootfs)
"""
import struct, sys, hashlib

P = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "tp_recovery.bin"
SRC = None
if "--sysupgrade" in sys.argv:
    _i = sys.argv.index("--sysupgrade")
    if _i + 1 < len(sys.argv):
        SRC = sys.argv[_i + 1]
d = open(P, "rb").read()
ok = True
def chk(cond, msg):
    global ok
    ok &= bool(cond)
    print(("  OK   " if cond else "  FAIL ") + msg)

print(f"file: {P}  size={len(d)} ({hex(len(d))})")
print(f"md5={hashlib.md5(d).hexdigest()}")
print(f"sha256={hashlib.sha256(d).hexdigest()}")

print("\n[1] size fits below the config partition (0x7c0000)")
chk(len(d) <= 0x7c0000, f"{hex(len(d))} <= 0x7c0000")

print("\n[2] U-Boot present in both bootloader regions")
for name, s, e in (("factory-uboot", 0x0, 0x30000), ("boot", 0x30000, 0x50000)):
    blk = d[s:e]
    has_uboot = b"U-Boot 1.1.3" in blk
    chk(has_uboot, f"{name} ({hex(s)}-{hex(e)}) contains 'U-Boot 1.1.3'")
    chk(blk[-16:] == b"\xff" * 16, f"{name} is 0xFF padded to the partition end")
    ver = blk[blk.find(b"U-Boot 1.1.3"):][:40].split(b"\0")[0].decode(errors="replace")
    print(f"         -> {ver}")

print("\n[3] TP-Link firmware header at 0x50000 (big-endian, version 3)")
h = d[0x50000:0x50000 + 0x200]
def be32(o): return struct.unpack(">I", h[o:o + 4])[0]
ver = struct.unpack("<I", h[0x00:0x04])[0]  # only this field is little-endian
hwid, hwrev, hwrevadd = be32(0x34), be32(0x38), be32(0x3c)
chk(ver == 3, f"header version = {ver} (expect 3)")
chk(hwid == 0xC200005, f"hw_id = {hwid:#x} (expect 0xc200005 = Archer C20 v5)")
chk(hwrevadd == 0x5, f"hw_rev_add = {hwrevadd:#x} (expect 0x5)")
chk(h[0x04:0x0d] == b"ver. 2.0\0", "vendor name = 'ver. 2.0'")

print("\n[4] payload offsets inside the firmware partition")
kernel_ofs, kernel_len = be32(0x74), be32(0x78)
rootfs_ofs, rootfs_len, fw_max = be32(0x7c), be32(0x80), be32(0x70)
chk(kernel_ofs == 0x200, f"kernel_ofs = {hex(kernel_ofs)}")
gap = rootfs_ofs - (kernel_ofs + kernel_len)
chk(0 <= gap <= 3, f"rootfs_ofs = {hex(rootfs_ofs)} is kernel_ofs+kernel_len aligned to 4 (gap {gap})")
chk(fw_max == 0x770000, f"fw_max_len = {hex(fw_max)} (firmware partition size)")
chk(rootfs_ofs + rootfs_len <= fw_max, f"{hex(rootfs_ofs + rootfs_len)} <= fw_max")

print("\n[5] squashfs image integrity at 0x50000 + rootfs_ofs")
off = 0x50000 + rootfs_ofs
chk(d[off:off + 4] == b"hsqs", f"squashfs magic 'hsqs' at {hex(off)}")
if d[off:off + 4] == b"hsqs":
    inodes, _mkfs_time, bs = struct.unpack("<III", d[off + 4:off + 16])
    bytes_used = struct.unpack("<Q", d[off + 40:off + 48])[0]
    ver_major, ver_minor = struct.unpack("<HH", d[off + 28:off + 32])
    print(f"         block_size={bs} inodes={inodes} squashfs_v={ver_major}.{ver_minor}")
    chk(bytes_used <= len(d) - off, f"bytes_used={bytes_used} fits in remaining {len(d)-off} bytes")
    chk(bytes_used == rootfs_len, f"bytes_used == header rootfs_len ({rootfs_len})")

print("\n[6] firmware section is a pristine OpenWrt sysupgrade image")
src = SRC or "src/openwrt-24.10.8-ramips-mt76x8-tplink_archer-c20-v5-squashfs-sysupgrade.bin"
try:
    s = open(src, "rb").read()
    chk(d[0x50000:] == s, f"bytes 0x50000.. == {src}")
except FileNotFoundError:
    print("  (source image not found, skipped)")

print("\nRESULT:", "PASS - image layout is correct" if ok else "FAIL - do not flash")
sys.exit(0 if ok else 1)
