# Flashing OpenWrt on a TP-Link Archer C20 v5

**English** · [বাংলা — বাংলায় পড়ুন](GUIDE.bn.md)

> [!TIP]
> **The one-minute version.** Download `tp_recovery.bin` → give your laptop the address
> `192.168.0.66` → put the file in a TFTP server's folder and start it → plug the router in while
> holding **RESET** → it fetches the file and installs OpenWrt by itself.
>
> If any of those words are new, keep reading. Every one of them is explained below, in order, with
> nothing assumed.

You do **not** need to know what a terminal is, what TFTP means, or what a checksum does. You need
one router, one cable, one laptop, and about twenty minutes.

> [!NOTE]
> **Which edition this walkthrough is for.** These steps flash the legacy **Recovery v24.10.8**
> image: after it boots, you set the root password and turn the radios on yourself. The published
> **25.12.6 editions — Fast (LuCI) and Flux — are preconfigured**: both radios on, admin on LAN and
> Wi-Fi, no first-login steps. See
> [After flashing a 25.12.6 edition](#after-flashing-a-25126-edition-fast-or-flux). Neither has been
> hardware-booted; Flux is a young third-party UI with no mt76x8 field reports.

**This guide is written for both Windows and Linux.** Every step that differs between them has both
versions, side by side, Windows first:

| Your computer | Where to look |
|---|---|
| 🪟 **Windows 10 / 11** (most people) | [Step 3 → Windows](#windows-10--11) · [Step 4 → Windows](#windows--tftpd64-the-easy-way) |
| 🐧 **Linux** | [Step 3 → Linux](#linux) · [Step 4 → Linux](#linux--tftpd-hpa-or-our-python-server) |
| 🍎 **macOS** | [Step 3 → macOS](#macos) · [Step 4 → macOS](#macos--the-built-in-server) |

---

## Read these three rules first

1. **Only for `Ver: 5.0`.** Look at the sticker under the router. If it says 1.0, 2.0, 3.0 or 4.0,
   stop — this file belongs to a different board and would damage it.
2. **Never upload a file called `sysupgrade.bin` to the TP-Link web page.** That is the mistake that
   actually breaks these routers. This guide uses TFTP, not the upgrade box.
3. **Do not cut the power** while the lights are blinking fast. Two minutes of patience.

> [!WARNING]
> Flashing firmware always carries some risk. The method below is the safest one that exists for
> this model — the vendor bootloader is never erased and can always try again — but it only works
> if you follow it.

---

## Contents

| | |
|---|---|
| [Step 1](#step-1--check-the-label-under-the-router) | Check the label under the router |
| [Step 2](#step-2--download-the-file-and-check-it) | Download the file and check it |
| [Step 3](#step-3--give-your-laptop-the-address-192168066) | Give your laptop the address `192.168.0.66` |
| [Step 4](#step-4--start-a-tftp-server) | Start a TFTP server (Tftpd64 on Windows) |
| [Step 5](#step-5--the-reset-dance) | The reset dance |
| [Step 6](#step-6--get-into-openwrt) | Get into OpenWrt |
| [Something went wrong](#something-went-wrong) | Troubleshooting |
| [Going back to TP-Link](#going-back-to-tp-links-firmware-optional) | Going back to TP-Link's firmware |

---

## What you need on the desk

| | |
|---|---|
| 🧭 **The router** | Archer C20 with `Ver: 5.0` on the label. US and EU builds both work. |
| 🔌 **One Ethernet cable** | The one from the box is fine. It goes in a **yellow LAN** port, never the blue WAN. |
| 💻 **A laptop** | Windows, macOS or Linux, with a real Ethernet port (not only Wi-Fi). |
| ⏱ **20 minutes** | And a power socket you will not kick. |

Everything else — the file, the checksums, a TFTP server, a checker — is in this repository.

---

## Step 1 — Check the label under the router

Turn the router upside down. On the sticker, find the line that says **Model** and **Ver:**

```
Model: Archer C20        Ver: 5.0
```

* `Ver: 5.0` → good, continue.
* Anything else → **stop here.** This file is only for v5.

---

## Step 2 — Download the file and check it

1. Download **[`tp_recovery.bin`](tp_recovery.bin)** from this repository.
2. Compare its fingerprint with the one in **[`checksums.txt`](checksums.txt)**. Compare **every
   character** — this is how you know the download did not break.

Open a terminal first, if you have never opened one:

| System | How to open a terminal |
|---|---|
| **Windows** | Press `Win + R`, type `cmd`, press Enter. |
| **Linux** | `Ctrl + Alt + T` on most desktops. |
| **macOS** | Press `Cmd + Space`, type `Terminal`, press Enter. |

Then, in the folder where you saved the file:

```bat
:: Windows — in the folder, e.g. C:\Users\you\Downloads
certutil -hashfile tp_recovery.bin MD5
```

```bash
# Linux
md5sum tp_recovery.bin

# macOS
md5 tp_recovery.bin
```

You must see exactly:

```
399e7e56b4edd3ea467a90462f7b32d0
```

> [!CAUTION]
> If the numbers differ even slightly, the download is corrupt. Delete it and download again. Do not
> flash a file that fails this check.

---

## Step 3 — Give your laptop the address `192.168.0.66`

The router, when it wakes up in recovery mode, looks for a server at exactly **`192.168.0.66`**.
That server is your laptop, so for a few minutes your laptop has to *be* that address. This is
called a static IP address, and it is a five-click job.

### Windows 10 / 11

1. Press `Win + R`, type `ncpa.cpl`, press Enter. A window with your network adapters opens.
2. Right-click the one called **Ethernet** (the cable one — not Wi-Fi) → **Properties**.
3. In the list, click **Internet Protocol Version 4 (TCP/IPv4)** → **Properties**.
4. Choose **Use the following IP address** and type:
   * IP address: `192.168.0.66`
   * Subnet mask: `255.255.255.0` (it fills in by itself)
   * Default gateway: *leave empty*
   * Preferred DNS server: *leave empty*
5. **OK** → **OK** → **Close**.

> [!NOTE]
> While this is set, that laptop has no internet over the cable. That is normal and lasts only until
> Step 6. Your Wi-Fi still works for everything else.

### Linux

Find your interface name first (`ip link`), then — assuming it is `eth0`:

```bash
sudo ip addr add 192.168.0.66/24 dev eth0
sudo ip link set eth0 up
ip addr show eth0 | grep 192.168.0.66     # should print the address back
```

If your desktop uses NetworkManager, the same thing in two commands:

```bash
nmcli con mod "Wired connection 1" \
    ipv4.method manual ipv4.addresses 192.168.0.66/24 ipv4.gateway ""
nmcli con up "Wired connection 1"
```

### macOS

1. System Settings → Network → your **Ethernet** service → **Details…**
2. **TCP/IP** → *Configure IPv4*: **Manually**
3. IP address `192.168.0.66`, Subnet mask `255.255.255.0`, Router empty → **OK**.

---

## Step 4 — Start a TFTP server

A TFTP server is a small program that hands one file to whoever asks for it. The router will ask;
your laptop must answer. Pick your system.

### Windows — Tftpd64, the easy way

This is what most people use. It is a small program with a window, no typing needed.

1. **Download the installer** (latest release, v4.74):
   **[Tftpd64 installer `--Recommended--Tftpd64_Installer_v4.74.exe`](https://github.com/PJO2/tftpd64/releases/download/v4.74/--Recommended--Tftpd64_Installer_v4.74.exe)**
   · all releases: <https://github.com/PJO2/tftpd64/releases/latest>

   Don't want to install anything? There is a
   **[portable zip](https://github.com/PJO2/tftpd64/releases/download/v4.74/tftpd64_portable_v4.74.zip)** —
   unzip it anywhere and run `tftpd64.exe` from the folder.

2. **Run it as administrator.** Windows will ask; click **Yes**. A server on port 69 needs that
   permission, so it will not work without it.

3. If the Windows firewall asks *"Allow Tftpd64 to communicate on these networks"*, tick
   **Private networks** and click **Allow access**.

4. In the Tftpd64 window, set two things:
   * **Current Directory** → click **Browse…** → choose the folder that contains
     `tp_recovery.bin`. The file name must show up in the list below.
   * **Server Interfaces** → open the dropdown and pick the adapter that shows **`192.168.0.66`**
     (usually called *Ethernet*). If you leave it on Wi-Fi, the router will never reach it.

5. Leave the window open on the **Tftp Server** tab. The **Log Viewer** at the bottom is where you
   will see the router asking for the file:

   ```
   Rcvd RRQ for /tp_recovery.bin from 192.168.0.2:1024
   ```

   That line — request received, from the router — is the whole point of this step. Nothing else in
   Tftpd64 needs touching.

> [!TIP]
> If the Log Viewer stays empty when the router asks, the two things to check are always the same:
> the **Server Interfaces** dropdown pointing at `192.168.0.66`, and the firewall.

### Linux — tftpd-hpa or our python server

Either works. `tftpd-hpa` is the classic one:

```bash
sudo apt install tftpd-hpa                       # Debian, Ubuntu, Mint
sudo sed -i 's|^TFTP_DIRECTORY=.*|TFTP_DIRECTORY="'"$PWD"'"|' /etc/default/tftpd-hpa
sudo systemctl restart tftpd-hpa
sudo systemctl status tftpd-hpa --no-pager       # should say: active (running)
```

The server now serves the folder you ran that in. Its log is the place to watch:

```bash
journalctl -u tftpd-hpa -f
```

Or use the dependency-free server in this repository, which prints every request as it happens:

```bash
sudo python3 tftp-serve.py
```

```text
[15:55:57] RRQ from 192.168.0.2:1024  'tp_recovery.bin'  opts=none
[15:55:57]   -> serving 6029627 bytes, blksize=512
[15:56:04]   -> transfer complete (6029627 bytes)
```

> [!IMPORTANT]
> On both systems the file must sit in the server's folder with exactly the name
> `tp_recovery.bin` — no `(1)`, no `.bin.bin`, no capital letters. And the firewall must allow
> **UDP port 69** from your local network.

### macOS — the built-in server

```bash
sudo launchctl load -w /System/Library/LaunchDaemons/tftp.plist
```

Point it at your folder by editing `/etc/inetd.conf` (uncomment the `tftp` line and set the directory
to the folder holding `tp_recovery.bin`), then watch `log stream --predicate 'process == "tftpd"'`.

---

## Step 5 — The reset dance

Same on every system.

1. **Unplug the router's power.** Everything off.
2. Plug the Ethernet cable from a **yellow LAN** port on the router to your laptop.
3. Find a pen or a paperclip. Press and **hold** the **RESET** hole on the back.
4. **While still holding**, plug the power back in.
5. Keep holding for about 7 seconds, and watch your TFTP window.
6. When it prints a request for `tp_recovery.bin`, **let go of RESET**.

The lights blink fast while the router receives and writes. The transfer takes a few seconds to a
minute, then the router reboots on its own.

### What you should see

```
Rcvd RRQ for /tp_recovery.bin from 192.168.0.2:1024     ← Tftpd64 on Windows
```

```
[15:55:57] RRQ from 192.168.0.2:1024 'tp_recovery.bin'  ← tftp-serve.py on Linux
[15:55:57]   -> serving 6029627 bytes, blksize=512
[15:56:04]   -> transfer complete (6029627 bytes)
```

`192.168.0.2` is the router talking to you. If nothing appears, jump to
[Something went wrong](#something-went-wrong).

> [!WARNING]
> Do not touch the power from the request until the reboot, even if nothing appears to happen for a
> minute.

---

## Step 6 — Get into OpenWrt

1. Put your laptop back on automatic network settings: on Windows the same `ncpa.cpl` window →
   **Obtain an IP address automatically**; on Linux `sudo nmcli con mod "Wired connection 1"
   ipv4.method auto && sudo nmcli con up "Wired connection 1"`, or undo with
   `sudo ip addr del 192.168.0.66/24 dev eth0`; on macOS back to *Using DHCP*.
2. Unplug and replug the Ethernet cable so the laptop asks for a fresh address.
3. Open **`http://192.168.1.1`** in a browser.

Log in as **`root`** with the password **empty**, then immediately set a password in
**System → Administration**. Wi-Fi is off by default — turn it on in **Network → Wireless** and set
your country.

> [!NOTE]
> The router's address changes from `192.168.0.1` (stock) to `192.168.1.1` (OpenWrt). That is
> expected. If nothing answers at `192.168.1.1`, wait 60 seconds and try again.

**On Windows, remember to close Tftpd64** (right-click its tray icon → Exit) and to switch the
adapter back to DHCP, or that machine will keep sitting on `192.168.0.66`.

---

## Something went wrong

| What you see | What it means | What to do |
|---|---|---|
| The TFTP log stays silent | The router never reached your laptop | Cable in a **LAN** port? Your IP really `192.168.0.66`? On Windows: **Server Interfaces** set to the Ethernet adapter, and the firewall allowing UDP 69? Then repeat Step 5. |
| `File not found` in the log | The server runs, but not in the right folder | Move `tp_recovery.bin` into the server's folder, restart the server, check the exact name. |
| Transfer finishes, router keeps blinking | The write did not take | Power-cycle and repeat Step 5. The vendor bootloader is intact and will accept the file again. This is normal on a first attempt. |
| `http://192.168.0.1` answers | You are in TP-Link **web** recovery, not TFTP | That mode wants a different file (`boot.bin`, built with the recipe in the [README](README.md)). Do not give it this image. |
| `http://192.168.1.1` does not answer | Still booting, or DHCP failed | Wait 60 s. Then set `192.168.1.10 / 255.255.255.0` on the laptop by hand. |
| No lights at all, ever | Something else is wrong | Last resort: the serial header `J1` inside the case, 115200 8n1. Do not bin the router before trying it. |
| **Windows:** Tftpd64 starts, then quits instantly | It was not allowed to bind port 69 | Close it and run it again **as administrator** (right-click → *Run as administrator*). |
| **Windows:** the log shows a different IP, not `192.168.0.2` | Something else on the network answered | Unplug other devices from that switch, or connect the router straight to the laptop. |

### The one mistake that breaks these boards

Uploading an OpenWrt **`sysupgrade.bin`** into the **stock TP-Link web interface**. That page expects
an image with the vendor bootloader inside it, accepts almost anything, writes half of it, and
stops. It is the reason most "bricked C20 v5" threads exist.

> [!CAUTION]
> TFTP, not the upgrade box. Never a bare sysupgrade file in the stock web UI.

---

## Going back to TP-Link's firmware (optional)

You do not have to. If you want to: download the stock `Archer C20(US)_V5` firmware from TP-Link,
build the `boot.bin` described in the [README](README.md), and flash it with the same TFTP method or
through TP-Link web recovery at `192.168.0.1`.

Keep `tp_recovery.bin` on your disk either way. It is the way back into OpenWrt.

---

## After flashing a 25.12.6 edition (Fast or Flux)

> [!NOTE]
> **Fast and Flux are published** —
> [Fast release](https://github.com/x-legion/archer-c20-v5-openwrt/releases/tag/v25.12.6-c20v5-fast)
> and [Flux release](https://github.com/x-legion/archer-c20-v5-openwrt/releases/tag/v25.12.6-c20v5-flux).
> Both are preconfigured; neither has been boot-tested on physical hardware.

Once either image is flashed, the first boot is already configured:

1. Connect by LAN cable, or join the Wi-Fi SSID `OpenWrt-C20V5` with WPA2-PSK `openwrt-c20v5`. Both
   radios are already on (2.4 GHz HT20, 5 GHz VHT40).
2. Open **`http://192.168.1.1`** (or **`https://192.168.1.1`**). **Fast** opens LuCI; **Flux** opens
   the Flux UI (`uhttpd.main.index_page='flux-home.html'`, Flux v0.2.0 plus a hidden `luci-base`).
3. There is no first-login setup: no onboarding, no radio-enable step, no password-change flow. The
   root password is baked as `openwrt-c20v5`.
4. Admin is reachable from LAN and Wi-Fi clients and blocked from WAN. LAN is `192.168.1.1/24` with
   DHCP; WAN is DHCP, with PPPoE available.

---

## Honest fine print

* The legacy `24.10.8` image was assembled from the official OpenWrt `24.10.8` sysupgrade image and
  stock bootloader dumps, and its structure was verified byte by byte (`verify.py`). The recipe is
  the one documented in [openwrt/openwrt PR #2623](https://github.com/openwrt/openwrt/pull/2623) and
  used by other C20 v5 owners.
* The `25.12.6` Fast and Flux images use official `25.12.6` Image Builder sysupgrades, the official
  `mktplinkfw2` header, and the same bootloader dumps. Their payloads were verified byte-for-byte
  with `python3 verify.py tp_recovery.bin --sysupgrade <sysupgrade.bin>`. **None of the three images
  has been booted on physical hardware by its maintainer.** Flux is a young third-party UI with no
  field reports on mt76x8 or 8 MB devices.
* The published `25.12.6` sysupgrades are 6,095,129 B (Fast) and 6,291,737 B (Flux); the earlier
  ≤5.0 MB design target was not met.
* They only touch the `factory-uboot`, `boot` and `firmware` flash regions. Your MAC address and
  radio calibration (`config`, `rom`, `romfile`, `radio`) are left alone.
* Not affiliated with TP-Link or the OpenWrt project, or with Tftpd64. TP-Link and Archer are
  trademarks of their owners; OpenWrt is a separate open-source project.
