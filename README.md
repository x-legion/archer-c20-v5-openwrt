# tp_recovery.bin — OpenWrt on a TP-Link Archer C20 v5

A ready-to-serve TFTP recovery image for **one** board: the TP-Link Archer C20 **v5** (US or EU).
It installs OpenWrt 24.10.8 over TFTP — the method that keeps the vendor bootloader in place.

**Download:** [**`tp_recovery.bin` from the release**](https://github.com/x-legion/archer-c20-v5-openwrt/releases/latest/download/tp_recovery.bin) — 6,029,627 bytes, or from [the site](https://x-legion.github.io/archer-c20-v5-openwrt/tp_recovery.bin). Same file, same checksum.<br>
**Walkthrough:** [English](GUIDE.md) · [বাংলা](GUIDE.bn.md)<br>
**Website:** https://x-legion.github.io/archer-c20-v5-openwrt/ — the guide there has an **EN / বাংলা** toggle.<br>
**Release:** https://github.com/x-legion/archer-c20-v5-openwrt/releases/tag/v24.10.8 — the image plus `checksums.txt`, `verify.py` and `tftp-serve.py`

> [!TIP]
> **New to flashing?** Read [`GUIDE.md`](GUIDE.md) (or [`GUIDE.bn.md`](GUIDE.bn.md)) first. It assumes
> nothing: how to open a terminal, how to click the static-IP boxes on Windows, macOS and Linux, what
> the TFTP log should say at each second. Twenty minutes, no prior knowledge.

| | |
|---|---|
| file | [`tp_recovery.bin`](tp_recovery.bin) |
| size | 6,029,627 bytes |
| md5 | `399e7e56b4edd3ea467a90462f7b32d0` |
| sha256 | `f2c96338d76590d2552ca75e7d23f38bc09149b688f95fcc8fc2e642a887abb4` |

Verify before you flash — the checks are in [`checksums.txt`](checksums.txt).

---

## Why this file exists

OpenWrt supports this board (`ramips/mt76x8`, device `tplink_archer-c20-v5`) but **cannot ship a
recovery image** for it: every installation path needs the vendor U-Boot inside the image, and that
bootloader is not redistributable. OpenWrt's release server therefore only offers
`…-squashfs-sysupgrade.bin`, which has no bootloader in it.

This image is the missing half. It is a 1:1 map of the first 5 MiB of flash:

| offset | partition | contents here |
|---|---|---|
| `0x000000`–`0x030000` | `factory-uboot` (192 KiB) | stock U-Boot dump, 0xFF-padded |
| `0x030000`–`0x050000` | `boot` (128 KiB) | stock U-Boot dump, 0xFF-padded |
| `0x050000`–… | `firmware` | `openwrt-24.10.8-…-tplink_archer-c20-v5-squashfs-sysupgrade.bin`, unmodified |

Both bootloader slots are filled, so it does not matter which one the loader reads after the write.
`config`, `rom`, `romfile` and `radio` (MAC address + calibration) are never touched.

Header, read back out of the shipped file:

```
version 3 · hw_id 0xc200005 · kernel_ofs 0x200 · rootfs_ofs 0x1F0E0C · fw_max_len 0x770000
squashfs 4.0 · 1,354 inodes · bytes_used 3,634,744 == rootfs_len
```

## Flash it in six steps

The long version — written for someone who has never opened a terminal — is in
**[GUIDE.md](GUIDE.md)** / **[GUIDE.bn.md](GUIDE.bn.md)**, and rendered with an **EN / বাংলা** toggle at
<https://x-legion.github.io/archer-c20-v5-openwrt/guide.html>. Windows and Linux are both covered
step by step; Windows is first because that is what most people are holding.

### 🪟 Windows

1. Set your Ethernet adapter to `192.168.0.66` / `255.255.255.0` (`Win + R` → `ncpa.cpl` → adapter →
   IPv4 properties).
2. Install **[Tftpd64 v4.74](https://github.com/PJO2/tftpd64/releases/download/v4.74/--Recommended--Tftpd64_Installer_v4.74.exe)**
   (all releases: <https://github.com/PJO2/tftpd64/releases/latest>) — or the
   [portable zip](https://github.com/PJO2/tftpd64/releases/download/v4.74/tftpd64_portable_v4.74.zip).
   Run it **as administrator**, allow it on **Private** networks.
3. In Tftpd64: **Current Directory** = this folder, **Server Interfaces** = the adapter showing
   `192.168.0.66`. Watch the **Log Viewer** for `Rcvd RRQ for /tp_recovery.bin from 192.168.0.2`.
4. Power the router on with **RESET** held; release when that line appears.

### 🐧 Linux

```bash
# 1. the laptop takes the recovery address
sudo ip addr add 192.168.0.66/24 dev eth0 && sudo ip link set eth0 up

# 2. serve this folder over TFTP (tftpd-hpa or this repo's server)
sudo python3 tftp-serve.py --bind 192.168.0.66

# 3. power the router on with RESET held, release when the log shows the request
```

### Both

```
4. wait ~90 s, then browse to http://192.168.1.1   (user root, no password — set one at once)
```

The router asks for the file by name, so it must sit in the TFTP root as exactly `tp_recovery.bin`.

## Repository map

| path | what |
|---|---|
| `index.html`, `guide.html`, `assets/` | the website (static, no build step) |
| `tp_recovery.bin` | the recovery image |
| `checksums.txt` | md5 / sha256 of the image |
| `verify.py` | re-reads the image layout: header, offsets, squashfs, bootloaders |
| `tftp-serve.py` | dependency-free read-only TFTP server (needs root for port 69) |
| `GUIDE.md` / `GUIDE.bn.md` | the beginner's walkthrough (Windows + Linux), in English and Bangla |
| `build-guide.py` | builds `guide.html` (both languages, EN default) from the two markdown files |

```bash
python3 verify.py tp_recovery.bin     # → RESULT: PASS
```

## Provenance

Assembled following the add-device notes for this board in
[openwrt/openwrt PR #2623](https://github.com/openwrt/openwrt/pull/2623) (commit `86e7353bff2a`),
from the official [OpenWrt 24.10.8 image](https://downloads.openwrt.org/releases/24.10.8/targets/ramips/mt76x8/)
and stock Archer C20 v5 bootloader dumps. Nothing is patched or re-signed.

**Honest limits.** The image's structure is verified byte by byte; it has **not** been booted on
physical hardware by its maintainer. Flashing firmware carries risk. Only for `Ver: 5.0` units —
v1–v4 are different boards and this file would damage them.

Not affiliated with TP-Link or the OpenWrt project. TP-Link and Archer are trademarks of their
owners; OpenWrt is a separate open-source project.

## Licence

The scripts and text here: MIT. The OpenWrt firmware inside: GPL-2.0 and others, per upstream.
The vendor bootloader remains the property of its owner and is included only because this device
cannot be recovered without it.
