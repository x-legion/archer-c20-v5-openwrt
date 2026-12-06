# PRODUCT.md

## Product
A single-purpose distribution for one board: `tp_recovery.bin`, a TFTP recovery image that installs
OpenWrt 24.10.8 on the **TP-Link Archer C20 v5 (US/EU)** — one of the few cheap 8 MiB / 64 MiB
MT7628 routers that OpenWrt supports but cannot ship a recovery image for, because the vendor
bootloader is not redistributable.

The site is a **distribution page and guide** in one: download the verified file, understand what is
inside it, and follow the steps to flash it without bricking the unit.

## Who it serves
Someone holding a C20 v5 — usually stock and unusable, or half-bricked by a bad flash — a laptop, an
Ethernet cable and about twenty minutes. Technical enough to open a terminal if told exactly what to
type; not necessarily comfortable with TFTP, partition offsets or hex.

## Surface mode
**Read** with a Persuade front. The visitor arrives with a problem, leaves with a file and a
procedure. Trust is built by measurement — byte counts, checksums, flash offsets — not adjectives.

## Real material (all true, all verified locally)
- `tp_recovery.bin` — 6,029,627 bytes, md5 `399e7e56b4edd3ea467a90462f7b32d0`, sha256 `f2c963…87abb4`
- firmware section = pristine `openwrt-24.10.8-ramips-mt76x8-tplink_archer-c20-v5-squashfs-sysupgrade.bin`
- bootloader sections = stock U-Boot 1.1.3 dumps (`0x0`, `0x30000`), 0xFF-padded to partition size
- flash map: `factory-uboot` 0x0–0x30000, `boot` 0x30000–0x50000, `firmware` 0x50000–0x7C0000
- header: v3, `hw_id 0xc200005`, `kernel_ofs 0x200`, `fw_max_len 0x770000`
- source: `openwrt/openwrt` add-device `86e7353bff2a`, PR #2623, target `ramips/mt76x8`

## The one action
Download `tp_recovery.bin`. Everything else supports that click.

## Truth constraints
No invented testimonials, no "supported devices" beyond the C20 v5, no claims of tested hardware
boot (the page says plainly it was assembled from verified parts, not bench-tested on the author's
bench). Contacts and links are real: GitHub repo + raw file URLs.

## Visual direction (settled, see DESIGN.md)
Bench-instrument world: graphite ground, cool cyan signal accent, amber reserved for warnings, mono
only for measurements and addresses. The artefact is the hero; the numbers are the proof.
