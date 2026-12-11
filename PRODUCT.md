# PRODUCT.md

## Product
A single-purpose distribution for one board: `tp_recovery.bin`, a TFTP recovery image that installs
OpenWrt on the **TP-Link Archer C20 v5 (US/EU)** — one of the few cheap 8 MiB / 64 MiB MT7628
routers that OpenWrt supports but cannot ship a recovery image for, because the vendor bootloader is
not redistributable. Three editions: legacy 24.10.8, and preconfigured 25.12.6 Fast and Flux.

The site is a **distribution page and guide** in one: download a verified file, understand what is
inside it, and follow the steps to flash it without bricking the unit.

## Editions
- **Recovery — v24.10.8** (current legacy, shipped): pristine upstream sysupgrade plus both
  bootloader slots; first-login setup required (root password, radios off).
- **Fast — v25.12.6-c20v5-fast** (released): 25.12.6 Image Builder image with LuCI over HTTPS;
  preconfigured on LAN and Wi-Fi, both radios on, no first-login steps.
- **Flux — v25.12.6-c20v5-flux** (released): Flux v0.2.0 as the default UI plus a hidden
  `luci-base` ubus runtime; same baked network/radio/admin config. Young third-party UI, no mt76x8
  field reports.

## 25.12.6 editions (published)
Both are published from the official OpenWrt 25.12.6 Image Builder (`PROFILE=tplink_archer-c20-v5`),
with the official `mktplinkfw2` header (layout `8MSUmtk`), vendor U-Boot dumps prefixed, and the
payload appended byte-identically. Each pair verifies with
`python3 verify.py tp_recovery.bin --sysupgrade <sysupgrade.bin>` → `RESULT: PASS`. Neither has been
hardware-booted by the maintainer.

- **Fast** — [release](https://github.com/x-legion/archer-c20-v5-openwrt/releases/tag/v25.12.6-c20v5-fast) ·
  `tp_recovery.bin` 6,422,809 B · md5 `f86a7cd293da5aec6a3e09713385d837` · sha256
  `60b6c2f78813688674e4c3bb527be1bebcf23c478eda255dd8cc8d2d6d068129`; sysupgrade 6,095,129 B ·
  sha256 `e8146f48885f458e696351cbe05e60c070c963a11f7be11a1ff0db29bab4bc20`
- **Flux** — [release](https://github.com/x-legion/archer-c20-v5-openwrt/releases/tag/v25.12.6-c20v5-flux) ·
  `tp_recovery.bin` 6,619,417 B · md5 `38bb33e88b46f2a645b402467ace20e0` · sha256
  `75ac14c6f1280a57d59640a45972885b18738b5df98915fca758efbeddf802bd`; sysupgrade 6,291,737 B ·
  sha256 `42d5f604b5d49fd2bbbf65e789fdbec8029db2bd2bd133b74938efc6bee50de4`

The earlier ≤5.0 MB design target was not met: the published sysupgrades are 6.0 MB and 6.3 MB, both
within the 7,798,784 B firmware partition cap (~1.66 MB headroom at the larger size).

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
Pick an edition and download its `tp_recovery.bin`. Everything else supports that click.

## Truth constraints
No invented testimonials, no "supported devices" beyond the C20 v5, no claims of tested hardware
boot (the page says plainly it was assembled from verified parts, not bench-tested on the author's
bench). Contacts and links are real: GitHub repo + raw file URLs.

## Visual direction (settled, see DESIGN.md)
Bench-instrument world: graphite ground, cool cyan signal accent, amber reserved for warnings, mono
only for measurements and addresses. The artefact is the hero; the numbers are the proof.
