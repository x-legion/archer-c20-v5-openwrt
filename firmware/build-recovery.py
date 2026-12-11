#!/usr/bin/env python3
"""Assemble a TP-Link Archer C20 v5 TFTP recovery image.

Recipe (openwrt/openwrt PR #2623, commit 86e7353bff2a):
    0x00000..0x30000  factory-uboot (vendor dump, 0xFF padded)
    0x30000..0x50000  boot          (vendor dump, 0xFF padded)
    0x50000..          OpenWrt sysupgrade image, appended byte-for-byte

The TP-Link v2 header is NOT generated here. It is already inside the sysupgrade
image, produced upstream by mktplinkfw2 with the 8MSUmtk layout. Nothing is
patched or re-signed.
"""
import argparse
import hashlib
import struct
import sys

FW_OFF = 0x50000
FW_MAX = 0x770000
EXPECTED = {
    "version": 3,
    "hw_id": 0xC200005,
    "hw_rev_add": 0x5,
    "fw_max_len": FW_MAX,
    "kernel_ofs": 0x200,
}


def be32(data, off):
    return struct.unpack(">I", data[off:off + 4])[0]


def le32(data, off):
    return struct.unpack("<I", data[off:off + 4])[0]


def check_header(img):
    h = img[:0x200]
    got = {
        "version": le32(h, 0x00),
        "hw_id": be32(h, 0x34),
        "hw_rev_add": be32(h, 0x3c),
        "fw_max_len": be32(h, 0x70),
        "kernel_ofs": be32(h, 0x74),
    }
    for key, want in EXPECTED.items():
        if got[key] != want:
            raise SystemExit(f"header {key}: {got[key]:#x}, expected {want:#x}")
    kernel_len = be32(h, 0x78)
    rootfs_ofs = be32(h, 0x7c)
    rootfs_len = be32(h, 0x80)
    gap = rootfs_ofs - (got["kernel_ofs"] + kernel_len)
    if not 0 <= gap <= 3:
        raise SystemExit(f"rootfs_ofs alignment gap {gap} out of range")
    if img[rootfs_ofs:rootfs_ofs + 4] != b"hsqs":
        raise SystemExit("no squashfs magic at rootfs_ofs")
    if len(img) > FW_MAX:
        raise SystemExit(f"image {len(img)} exceeds firmware cap {FW_MAX}")
    return got


def slot(data, size, name):
    if len(data) > size:
        raise SystemExit(f"{name} dump is {len(data)} > {size}")
    return data + b"\xff" * (size - len(data))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--factory", required=True, help="factory-uboot dump (0x0..0x30000)")
    p.add_argument("--boot", required=True, help="boot U-Boot dump (0x30000..0x50000)")
    p.add_argument("--sysupgrade", required=True)
    p.add_argument("--output", default="tp_recovery.bin")
    a = p.parse_args()

    img = open(a.sysupgrade, "rb").read()
    check_header(img)
    factory = slot(open(a.factory, "rb").read(), 0x30000, "factory-uboot")
    boot = slot(open(a.boot, "rb").read(), 0x20000, "boot")
    if b"U-Boot 1.1.3" not in factory or b"U-Boot 1.1.3" not in boot:
        raise SystemExit("vendor U-Boot signature missing in a bootloader slot")

    out = factory + boot + img
    if len(out) > 0x7C0000:
        raise SystemExit("recovery image would overrun the flash")
    open(a.output, "wb").write(out)
    sha = hashlib.sha256(out).hexdigest()
    print(f"{a.output}: {len(out)} bytes sha256 {sha}")
    print("header: official, unmodified; payload byte-for-byte identical")


if __name__ == "__main__":
    sys.exit(main())
