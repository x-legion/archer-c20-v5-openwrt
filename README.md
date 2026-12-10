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

## Editions

| edition | status | what it is | first boot |
|---|---|---|---|
| **Recovery — v24.10.8** | **current, shipped** — [release v24.10.8](https://github.com/x-legion/archer-c20-v5-openwrt/releases/tag/v24.10.8) | Pristine official 24.10.8 sysupgrade appended after both bootloader slots. Nothing pruned, nothing preconfigured. | LuCI at `192.168.1.1`, `root` with no password, Wi-Fi off. Set a password and enable the radios. |
| **Fast — v25.12.6-c20v5-fast** | **planned — not yet built or published** | Pruned 25.12.6 Image Builder image with a baked config: both radios on, admin on LAN and Wi-Fi, no onboarding. | Open `http://192.168.1.1` from a LAN cable or a Wi-Fi client. No first-login steps. |

Only the Recovery edition exists as a file today. The Fast edition has no image, final size,
checksum or download yet; its build inputs are listed below.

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

## Planned Fast edition — build inputs

**Status: planned / not yet built or published.** No image, checksum, size or download exists for
this edition. The numbers below are targets and inputs, not results. 25.12.6 is the current stable
release; 24.10 is EOL.

Built with the OpenWrt 25.12.6 Image Builder, target `ramips/mt76x8`:

```bash
make image PROFILE=tplink_archer-c20-v5 \
  PACKAGES="luci-ssl" \
  DISABLED_SERVICES="urngd" \
  FILES=files/
```

`PACKAGES` starts from `luci-ssl` and removes only kernel modules verified unused on this board;
nothing else is dropped. `FILES=files/` carries the baked configuration and a fixed root password
hash in `files/etc/shadow`.

**Baked configuration**

- LAN `192.168.1.1/24` with DHCP; WAN DHCP, with PPPoE available.
- Both radios enabled on first boot: 2.4 GHz HT20, 5 GHz VHT40.
- `br-lan` bridge; software flow offload on; SQM off.
- `uhttpd` on `0.0.0.0:80` and `0.0.0.0:443`; LuCI HTTPS kept (the HTTP→HTTPS delta is 5.6 KB on
  25.12.6).
- Firewall: LAN input `ACCEPT`, rule `lan`→`80/443/tcp` `ACCEPT`, WAN input `REJECT`.
- No first-login onboarding, no password-change flow, no radio-enable steps.

**Admin access.** Reachable from Wi-Fi clients and from a LAN cable; blocked from WAN.

**Size targets.** Target image ≤5.0 MB, overlay ≥2.5 MB free. Reference: the stock 25.12.6 sysupgrade
for this device is 6,095,129 B, and the firmware partition cap is 7,798,784 B (about 1.66 MB
headroom).

The Fast edition will use the same assembly as the Recovery image: official header untouched, vendor
bootloader dumps prefixed, sysupgrade appended. `verify.py` will gain `--sysupgrade` to compare the
appended payload byte-for-byte.

## Flux edition (planned, second variant)

**Status: planned variant — not built, not published, not hardware-tested.** No image, final image
size, checksum or download exists. This is a separate UI variant, not a replacement for the Recovery
or Fast editions.

**Verdict.** RISKY as the sole admin UI; viable as a second, clearly-labeled variant. Flux is a
6-day-old project (as of 2026-12-10: repository created 2026-12-04, v0.1.9 on 2026-12-09, 14 stars,
1 open issue, no security advisories, GPL-3.0-or-later), explicitly targeting OpenWrt 25.12.x. There
are no field reports on mt76x8 or 8 MB devices — it is untested here, and not proven safe.

**Architecture.** A prebuilt static Svelte SPA served by the stock `uhttpd`; actions go through
`/ubus` + `rpcd`. No resident daemon. Distributed as `.apk` only, `PKGARCH:=all`, so `mipsel_24kc`
is fine. Core apk: 333,510 B; `flux-full` meta package: 1,904 B. SPA payload: 276.5 KB gzip /
765.5 KB raw.

**Dependencies.** Core `flux` → `uhttpd`, `uhttpd-mod-ubus`, `rpcd`, `rpcd-mod-file`,
`rpcd-mod-luci`, `ucode`, `ucode-mod-fs`, `ucode-mod-rtnl`. `flux-full` adds `rpcd-mod-iwinfo`,
`rpcd-mod-rpcsys`, `px5g`, `cgi-io`, `etherwake`.

**Recommended build shape (v1).** `flux-full` + `luci-base` only: drop `luci`, `luci-light`,
`luci-ssl`, every `luci-mod-*`, every `luci-theme-*`, every `luci-app-*`. `luci-base` stays because
it provides the `luci` ubus object Flux calls for `setPassword` and `getLEDs` (the timezone calls
have a fallback). `luci-rpc` comes from `rpcd-mod-luci` and survives. Set
`uhttpd.main.index_page='flux-home.html'` so `/` opens Flux. Flux becomes the default and only
*visible* admin UI; `luci-base` is a small hidden runtime/break-glass provider (~151 KB compressed).
Expected saving vs full LuCI: roughly 250–350 KB compressed — an estimate, not measured.

**A true LuCI-free v1 is not recommended.** Removing `luci-base` breaks Flux's password change
(`ubus call luci setPassword`) and the LED trigger picker, and `/` returns 404 unless `index_page` is
repointed. Making that work needs a local fork or stub ucode plugin — no longer just the released
apk.

**HTTPS.** Add a `libustream-*` TLS provider + `px5g-mbedtls`; without it Flux cannot serve an HTTPS
login.

**Gaps vs LuCI.** No attended-sysupgrade/owut UI, no per-package advanced package flags, no granular
switch-port/VLAN page, and no LuCI app ecosystem (SQM/mwan3 UI).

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
