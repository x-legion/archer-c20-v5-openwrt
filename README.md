# tp_recovery.bin — OpenWrt on a TP-Link Archer C20 v5

Ready-to-serve TFTP recovery images for **one** board: the TP-Link Archer C20 **v5** (US or EU).
Three editions: legacy OpenWrt 24.10.8, and preconfigured 25.12.6 **Fast** (LuCI) and **Flux**.

**Legacy download:** [**`tp_recovery.bin` from release v24.10.8**](https://github.com/x-legion/archer-c20-v5-openwrt/releases/tag/v24.10.8) — 6,029,627 bytes, or from [the site](https://x-legion.github.io/archer-c20-v5-openwrt/tp_recovery.bin). Same file, same checksum.<br>
**25.12.6 releases:** [**Fast**](https://github.com/x-legion/archer-c20-v5-openwrt/releases/tag/v25.12.6-c20v5-fast) · [**Flux**](https://github.com/x-legion/archer-c20-v5-openwrt/releases/tag/v25.12.6-c20v5-flux) — preconfigured, no first-login steps.<br>
**Walkthrough:** [English](GUIDE.md) · [বাংলা](GUIDE.bn.md)<br>
**Website:** https://x-legion.github.io/archer-c20-v5-openwrt/ — the guide there has an **EN / বাংলা** toggle.<br>
**Legacy release:** https://github.com/x-legion/archer-c20-v5-openwrt/releases/tag/v24.10.8 — the image plus `checksums.txt`, `verify.py` and `tftp-serve.py`

> [!TIP]
> **New to flashing?** Read [`GUIDE.md`](GUIDE.md) (or [`GUIDE.bn.md`](GUIDE.bn.md)) first. It assumes
> nothing: how to open a terminal, how to click the static-IP boxes on Windows, macOS and Linux, what
> the TFTP log should say at each second. Twenty minutes, no prior knowledge.

| | |
|---|---|
| legacy file | [`tp_recovery.bin`](tp_recovery.bin) |
| size | 6,029,627 bytes |
| md5 | `399e7e56b4edd3ea467a90462f7b32d0` |
| sha256 | `f2c96338d76590d2552ca75e7d23f38bc09149b688f95fcc8fc2e642a887abb4` |

Verify before you flash — the checks are in [`checksums.txt`](checksums.txt); the 25.12.6 checksums
are under [Editions](#editions).

---

## Editions

| edition | status | what it is | first boot |
|---|---|---|---|
| **Recovery — v24.10.8** | **current legacy, shipped** — [release v24.10.8](https://github.com/x-legion/archer-c20-v5-openwrt/releases/tag/v24.10.8) | Pristine official 24.10.8 sysupgrade appended after both bootloader slots. Nothing pruned, nothing preconfigured. | LuCI at `192.168.1.1`, `root` with no password, Wi-Fi off. Set a password and enable the radios. |
| **Fast — v25.12.6-c20v5-fast** | **released** — [release v25.12.6-c20v5-fast](https://github.com/x-legion/archer-c20-v5-openwrt/releases/tag/v25.12.6-c20v5-fast) | 25.12.6 Image Builder image with a baked config. LuCI over HTTPS. | Open `http://192.168.1.1` from LAN or Wi-Fi; root password `openwrt-c20v5`. No first-login steps. |
| **Flux — v25.12.6-c20v5-flux** | **released** — [release v25.12.6-c20v5-flux](https://github.com/x-legion/archer-c20-v5-openwrt/releases/tag/v25.12.6-c20v5-flux) | 25.12.6 image with Flux v0.2.0 as the default UI and a hidden `luci-base` ubus runtime; no LuCI UI modules, themes or apps. | Open `http://192.168.1.1` from LAN or Wi-Fi; root password `openwrt-c20v5`. Flux opens, no first-login steps. |

**Published 25.12.6 artefacts**

- **Fast** — `tp_recovery.bin` 6,422,809 B · md5 `f86a7cd293da5aec6a3e09713385d837` · sha256
  `60b6c2f78813688674e4c3bb527be1bebcf23c478eda255dd8cc8d2d6d068129`
  — sysupgrade 6,095,129 B · sha256 `e8146f48885f458e696351cbe05e60c070c963a11f7be11a1ff0db29bab4bc20`
- **Flux** — `tp_recovery.bin` 6,619,417 B · md5 `38bb33e88b46f2a645b402467ace20e0` · sha256
  `75ac14c6f1280a57d59640a45972885b18738b5df98915fca758efbeddf802bd`
  — sysupgrade 6,291,737 B · sha256 `42d5f604b5d49fd2bbbf65e789fdbec8029db2bd2bd133b74938efc6bee50de4`

Both were built from the official OpenWrt 25.12.6 Image Builder (`PROFILE=tplink_archer-c20-v5`),
with the official `mktplinkfw2` header (layout `8MSUmtk`), vendor U-Boot dumps prefixed, and the
payload appended byte-identically. Verify a downloaded pair with:

```bash
python3 verify.py tp_recovery.bin --sysupgrade <sysupgrade.bin>   # → RESULT: PASS
```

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
`config`, `rom`, `romfile` and `radio` (MAC address + calibration) are never touched. The 25.12.6
Fast and Flux editions use the same `0x50000` split with their own sysupgrade payloads.

Header, read back out of the legacy shipped file:

```
version 3 · hw_id 0xc200005 · kernel_ofs 0x200 · rootfs_ofs 0x1F0E0C · fw_max_len 0x770000
squashfs 4.0 · 1,354 inodes · bytes_used 3,634,744 == rootfs_len
```

## How the header is merged

The upstream recipe for this board, from
[openwrt/openwrt PR #2623](https://github.com/openwrt/openwrt/pull/2623) (commit `86e7353bff2a`),
verbatim:

```bash
dd if=/dev/zero of=tp_recovery.bin bs=196608 count=1
dd if=tpl.bin of=tmp.bin bs=131584 count=1
dd if=tmp.bin of=boot.bin bs=512 skip=1
cat boot.bin >> tp_recovery.bin
cat owrt.bin >> tp_recovery.bin
```

This repository uses the same shape with local dumps: `0x30000` of `factory-uboot`, `0x20000` of
`boot` (both stock U-Boot 1.1.3, 0xFF-padded), then the unmodified sysupgrade. `0x50000` is 327,680
bytes, and the file is exactly 327,680 bytes plus the sysupgrade.

The 512-byte header is not written here. It is generated upstream by OpenWrt's `mktplinkfw2` and
stays exactly as produced for layout `8MSUmtk`:

```
version 3 · hw_id 0xc200005 · hw_rev 0x1 · hw_rev_add 0x5
kernel_ofs 0x200 · fw_max_len 0x770000 · boot_ofs 0 · boot_len 0
```

Nothing is patched or re-signed. The sysupgrade is appended byte-for-byte at `0x50000`; `verify.py`
compares `d[0x50000:]` against it.

## Flash it in six steps

The TFTP mechanics are identical for all three editions; only the first login differs. The long
version — written for someone who has never opened a terminal — is in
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
4. wait ~90 s, then browse to http://192.168.1.1
   legacy 24.10.8:  user root, no password — set one at once
   Fast / Flux:     user root, password openwrt-c20v5 — already configured
```

The router asks for the file by name, so it must sit in the TFTP root as exactly `tp_recovery.bin`.

## Fast edition — build inputs (built and published)

**Status: built and published** — [release v25.12.6-c20v5-fast](https://github.com/x-legion/archer-c20-v5-openwrt/releases/tag/v25.12.6-c20v5-fast).
Built from the official OpenWrt 25.12.6 Image Builder, target `ramips/mt76x8`, with
`PROFILE=tplink_archer-c20-v5`; 25.12.6 is current stable and 24.10 is EOL.

Reproduce with the repository script:

```bash
firmware/build-image.sh fast
```

It downloads the official Image Builder (sha256 pinned) and runs the equivalent of:

```bash
make image PROFILE=tplink_archer-c20-v5 \
  PACKAGES="luci-ssl" \
  DISABLED_SERVICES="urngd" \
  FILES="firmware/files" \
  EXTRA_IMAGE_NAME="c20v5-fast"
```

`firmware/files/` carries the baked UCI defaults and the fixed root password hash. `luci-ssl` keeps
the LuCI UI on HTTPS.

**Baked configuration**

- LAN `192.168.1.1/24` with DHCP; WAN DHCP, with PPPoE available.
- Both radios enabled on first boot: 2.4 GHz HT20, 5 GHz VHT40. SSID `OpenWrt-C20V5`, WPA2-PSK
  `openwrt-c20v5`.
- Root password `openwrt-c20v5`, baked into `/etc/shadow`.
- `br-lan` bridge; software flow offload on; SQM off.
- `uhttpd` on `0.0.0.0:80` and `0.0.0.0:443`; the visible admin UI is LuCI over HTTPS.
- Firewall: LAN input `ACCEPT`, rule `lan`→`80/443/tcp` `ACCEPT`, WAN input `REJECT`.
- No first-login onboarding, no password-change flow, no radio-enable steps.

**Admin access.** Reachable from Wi-Fi clients and from a LAN cable; blocked from WAN.

**Actual size.** The published sysupgrade is 6,095,129 B; firmware partition cap is 7,798,784 B
(about 1.66 MB headroom). The earlier ≤5.0 MB design target was not met.

The Fast recovery image uses the same assembly as the legacy Recovery image: official header
untouched, vendor bootloader dumps prefixed, sysupgrade appended. `firmware/build-recovery.py`
performs the assembly, and `verify.py --sysupgrade` compares the appended payload byte-for-byte.

## Flux edition (released, second variant)

**Status: released** — [release v25.12.6-c20v5-flux](https://github.com/x-legion/archer-c20-v5-openwrt/releases/tag/v25.12.6-c20v5-flux).
`tp_recovery.bin` 6,619,417 B · md5 `38bb33e88b46f2a645b402467ace20e0` · sha256
`75ac14c6f1280a57d59640a45972885b18738b5df98915fca758efbeddf802bd`; sysupgrade 6,291,737 B ·
sha256 `42d5f604b5d49fd2bbbf65e789fdbec8029db2bd2bd133b74938efc6bee50de4`. Verified with
`verify.py --sysupgrade` → `RESULT: PASS`; not boot-tested on hardware.

**What it is.** Flux v0.2.0 is the default and only *visible* admin UI, plus a hidden `luci-base`
ubus runtime. LuCI UI modules, themes and apps are omitted; `uhttpd.main.index_page='flux-home.html'`
so `/` opens Flux. The baked config is the same as Fast: LAN `192.168.1.1/24` + DHCP, WAN
DHCP/PPPoE, both radios on (SSID `OpenWrt-C20V5`, WPA2-PSK `openwrt-c20v5`), root password
`openwrt-c20v5`, admin allowed from LAN/Wi-Fi and blocked from WAN, no first-login flow.

**Verdict.** RISKY as the sole admin UI; viable as a second, clearly-labeled variant. Flux is a young
third-party project (repository created 2026-12-04; v0.2.0 published 2026-12-09;
GPL-3.0-or-later), explicitly targeting OpenWrt 25.12.x. There are no field reports on mt76x8 or
8 MB devices — it is untested here, and not proven safe.

**Architecture.** A prebuilt static Svelte SPA served by the stock `uhttpd`; actions go through
`/ubus` + `rpcd`. No resident daemon. Distributed as `.apk` only, `PKGARCH:=all`, so `mipsel_24kc`
is fine.

**Build shape.** `firmware/build-image.sh flux` uses `PACKAGES='flux-full luci-base'` and
`firmware/files-flux/`; add the signed Flux feed first (the two commands are in the script header).
`luci-base` stays because it provides the `luci` ubus object Flux calls for `setPassword` and
`getLEDs`; `luci-rpc` comes from `rpcd-mod-luci` and survives. Dropping `luci-base`
breaks Flux's password change and the LED trigger picker, so a true LuCI-free build would need a
local fork or stub ucode plugin — not just the released apk.

**HTTPS.** Keep a `libustream-*` TLS provider + `px5g-mbedtls`; without it Flux cannot serve an HTTPS
login.

**Gaps vs LuCI.** No attended-sysupgrade/owut UI, no per-package advanced package flags, no granular
switch-port/VLAN page, and no LuCI app ecosystem (SQM/mwan3 UI).

## Repository map

| path | what |
|---|---|
| `index.html`, `guide.html`, `assets/` | the website (static, no build step) |
| `tp_recovery.bin` | the legacy 24.10.8 recovery image; Fast/Flux assets are on their releases |
| `firmware/build-image.sh` | reproduces the Fast or Flux Image Builder build |
| `firmware/build-recovery.py` | assembles a recovery image from the U-Boot dumps and sysupgrade |
| `firmware/files/`, `firmware/files-flux/` | baked UCI defaults for Fast and Flux |
| `checksums.txt` | md5 / sha256 of the legacy image |
| `verify.py` | re-reads the layout; `--sysupgrade <file>` also checks the payload bytes |
| `tftp-serve.py` | dependency-free read-only TFTP server (needs root for port 69) |
| `GUIDE.md` / `GUIDE.bn.md` | the beginner's walkthrough (Windows + Linux), in English and Bangla |
| `build-guide.py` | builds `guide.html` (both languages, EN default) from the two markdown files |

```bash
python3 verify.py tp_recovery.bin --sysupgrade <sysupgrade.bin>   # → RESULT: PASS
```

## Provenance

Assembled following the add-device notes for this board in
[openwrt/openwrt PR #2623](https://github.com/openwrt/openwrt/pull/2623) (commit `86e7353bff2a`).
The legacy Recovery image uses the official
[OpenWrt 24.10.8 image](https://downloads.openwrt.org/releases/24.10.8/targets/ramips/mt76x8/); Fast
and Flux use the official
[OpenWrt 25.12.6 Image Builder](https://downloads.openwrt.org/releases/25.12.6/targets/ramips/mt76x8/).
Both carry stock Archer C20 v5 bootloader dumps. Nothing is patched or re-signed.

**Honest limits.** Every image's structure is verified byte by byte; **none has been booted on
physical hardware by its maintainer**. Flashing firmware carries risk. Only for `Ver: 5.0` units —
v1–v4 are different boards and this file would damage them. Flux is a young third-party UI with no
field reports on mt76x8 or 8 MB devices; treat it as a clearly-labeled second variant.

Not affiliated with TP-Link or the OpenWrt project. TP-Link and Archer are trademarks of their
owners; OpenWrt is a separate open-source project.

## Licence

The scripts and text here: MIT. The OpenWrt firmware inside: GPL-2.0 and others, per upstream.
The vendor bootloader remains the property of its owner and is included only because this device
cannot be recovered without it.
