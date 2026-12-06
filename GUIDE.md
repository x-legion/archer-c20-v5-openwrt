# Flashing OpenWrt on a TP-Link Archer C20 v5 — the beginner's guide

This guide assumes you have **never** used a terminal, a TFTP server, or flashed a router.
It is written for the **Archer C20 v5** only. Read it once before you start, then follow it step by step.

Everything you need is in this repository:

| file | what it is |
|---|---|
| `tp_recovery.bin` | the firmware file you will send to the router (6,029,627 bytes) |
| `checksums.txt` | the fingerprints of that file, so you can prove it downloaded intact |
| `tftp-serve.py` | a tiny TFTP server, in case you don't want to install one |
| `verify.py` | an optional program that shows what is inside the file |

> **Read this first.** Flashing firmware can brick a router. This method is the safest one that
> exists for this model — the vendor bootloader stays in place and can always try again — but you
> still have to follow it. Do not unplug the router while it is receiving the file.

---

## Step 1 — Check the router is really a v5

Turn the router upside down. On the label, find the line that says **Model** and **Ver:**

```
Model: Archer C20          Ver: 5.0
```

* `Ver: 5.0` → you are in the right place.
* `Ver: 1.0`, `2.0`, `3.0`, `4.0` → **stop**. This file is only for v5, and using it on another
  version can make the router unrecoverable.
* `Ver: 5.0` from the US or the EU shop both work with this file.

You also need, on the desk:

1. One **Ethernet cable** (the one that came in the box is fine).
2. A laptop or PC with a **wired Ethernet port** running Windows, macOS or Linux.
3. About **20 minutes** and a power socket you won't kick.

---

## Step 2 — Download the file and check it

1. Download `tp_recovery.bin` from this repository.
2. Open `checksums.txt` and compare the fingerprints. Compare **every character**.

**On Windows** (Command Prompt, in the folder you downloaded to):

```bat
certutil -hashfile tp_recovery.bin MD5
```

**On macOS:**

```bash
md5 tp_recovery.bin
```

**On Linux:**

```bash
md5sum tp_recovery.bin
```

You must get exactly:

```
399e7e56b4edd3ea467a90462f7b32d0
```

If it does not match, the download broke. Download it again — do not flash a file that fails this.

---

## Step 3 — Give your laptop the address 192.168.0.66

The router, when it wakes up in recovery mode, will look for a server at exactly **192.168.0.66**.
That server is your laptop, so the laptop needs that address for a few minutes.

**Windows 10 / 11**

1. Press `Win + R`, type `ncpa.cpl`, press Enter. (Or: Settings → Network → Change adapter options.)
2. Right-click your **Ethernet** adapter → **Properties**.
3. Select **Internet Protocol Version 4 (TCP/IPv4)** → **Properties**.
4. Choose **Use the following IP address** and fill in:
   * IP address: `192.168.0.66`
   * Subnet mask: `255.255.255.0`
   * Default gateway: *leave empty*
   * DNS: *leave empty*
5. OK, OK, Close.

**macOS**

1. System Settings → Network → your **Ethernet** service → **Details…**
2. **TCP/IP** → Configure IPv4: **Manually**
3. IP address `192.168.0.66`, Subnet mask `255.255.255.0`, Router empty → **OK**.

**Linux** (adjust `eth0` to your interface name):

```bash
sudo ip addr add 192.168.0.66/24 dev eth0
sudo ip link set eth0 up
```

You can undo this after flashing (Windows: switch back to *Obtain an IP address automatically*;
Linux: `sudo ip addr del 192.168.0.66/24 dev eth0`).

---

## Step 4 — Start a TFTP server on your laptop

A TFTP server is just a program that hands one file to whoever asks. Put `tp_recovery.bin` in its
folder and start it.

### Easiest, with nothing to install (Windows, macOS, Linux)

You need Python 3, which is already on macOS and Linux, and free from
[python.org](https://www.python.org/downloads/) on Windows. Open a terminal **in the folder that
holds `tp_recovery.bin`** and run our server:

```bash
# Linux and macOS
sudo python3 tftp-serve.py

# Windows (open Command Prompt as Administrator in that folder)
python tftp-serve.py
```

It prints `TFTP server on 0.0.0.0:69` and then a line every time a router asks for the file.

### Or with a normal program

* **Windows:** install [Tftpd64](https://pjo2.github.io/tftpd64/) (or SolarWinds TFTP Server),
  set its *Base Directory* to the folder holding `tp_recovery.bin`, and start the service.
  Tftpd64 binds all interfaces, which is fine — the router will ask for 192.168.0.66 itself.
* **Linux:** `sudo apt install tftpd-hpa`, then set `TFTP_DIRECTORY="/path/to/this/folder"` in
  `/etc/default/tftpd-hpa` and `sudo systemctl restart tftpd-hpa`.
* **macOS:** the built-in server works: edit `/etc/inetd.conf`, uncomment the `tftp` line so the
  directory points at your folder, then `sudo launchctl load -w /System/Library/LaunchDaemons/tftp.plist`.

> **Firewall:** if Windows Defender or Little Snitch asks whether to allow incoming connections,
> **allow** it. A blocked UDP port 69 is the single most common reason this fails.
> Use a *Private* network, not a *Public* one — Windows blocks more on Public.

Leave the server running. Do not close that window.

---

## Step 5 — The reset dance

1. **Unplug the router's power.** Everything off.
2. Plug the Ethernet cable from a **LAN** port on the router (any of the yellow ones — **not** the
   blue WAN port) into your laptop.
3. Find a pen or a paperclip. Press and **hold** the **RESET** hole on the back.
4. **While still holding**, plug the power back in.
5. Keep holding for about 7 seconds. Watch the lights and, more importantly, your TFTP window.
6. When the TFTP window prints a request for `tp_recovery.bin`, **let go of RESET**.

The lights blink fast while the router is receiving and writing. The transfer takes a few seconds
to a minute, then the router reboots by itself.

**Do not touch the power during this part.** Give it 2 minutes even if nothing seems to happen.

### What you should see, in order

```
[15:55:57] RRQ from 192.168.0.2:1024  'tp_recovery.bin'  opts=none
[15:55:57]   -> serving 6029627 bytes, blksize=512
[15:56:04]   -> transfer complete (6029627 bytes)
```

*(The numbers in brackets are just the time of day; the words matter.)*

The router's address `192.168.0.2` in that first line is the proof you are talking to the right
device. If your server never prints anything, go to Troubleshooting.

---

## Step 6 — Connect to OpenWrt

1. Put your laptop's network settings back to automatic (DHCP).
2. Unplug and replug the Ethernet cable, or unplug it from the laptop and plug it back in, so your
   laptop asks for a fresh address.
3. Open `http://192.168.1.1` in a browser.

The first screen is LuCI, OpenWrt's web interface. **Log in as `root` and leave the password
empty**, then set a password immediately (**System → Administration**).

Then, on the same page or over SSH:

```bash
ssh root@192.168.1.1
passwd
```

Wi-Fi is switched off by default. Turn it on in **Network → Wireless** and set your country, so
the 5 GHz radio gets the right channels.

That's it — you are running OpenWrt 24.10.8 on a router that cost about €20.

---

## Troubleshooting

| What you see | What it means | What to do |
|---|---|---|
| The TFTP window stays silent | The router never reached your laptop | Check the cable is in a **LAN** port, your IP really is 192.168.0.66, and the firewall allows UDP 69. Retry from Step 5. |
| `File not found` in the TFTP log | The server is running, but not in the folder with the file | Move `tp_recovery.bin` into the server's root folder and restart the server. Check the name is exactly `tp_recovery.bin`, no `(1)` and no `.bin.bin`. |
| The transfer finishes but the router keeps blinking | The write did not take | Press RESET and power-cycle again and repeat Step 5. The stock bootloader is still there and will accept the file again. This is normal on the first try. |
| `http://192.168.0.1` answers | You are in TP-Link **web** recovery, not TFTP | That mode wants a different file (`boot.bin`, built by the recipe in the repo README). Either use it, or stay on the TFTP method. |
| `http://192.168.1.1` does not answer | OpenWrt is still booting, or DHCP failed | Wait 60 s. Then set a static `192.168.1.10 / 255.255.255.0` on the laptop if DHCP is unavailable. |
| Everything is dead, no lights at all | Something else went wrong | Last resort is the serial console (header `J1` inside the case, 115200 8n1). Do not throw the router away before trying that. |

### The one mistake that bricks these routers

Uploading an **OpenWrt `sysupgrade.bin`** to the **stock TP-Link web interface**. That interface
expects an image with the vendor bootloader inside it, quietly accepts almost anything, and leaves
the router half-written. It is the reason most "bricked C20 v5" threads exist. Use the TFTP method
in this guide, or the `boot.bin` recipe in the README — never a bare sysupgrade file from the stock
UI.

---

## Going back to TP-Link's firmware (optional)

You do not need to. If you want to: download the stock `Archer C20(US)_V5` firmware from TP-Link,
build the `boot.bin` described in the repository README, and flash it with the TFTP method above or
through TP-Link web recovery at `192.168.0.1`. Keep `tp_recovery.bin` on your disk either way — it is
the way back into OpenWrt.

---

## Honest fine print

* This image was assembled from the official OpenWrt `24.10.8` sysupgrade image and the stock
  bootloader dumps, and its structure was verified byte by byte (`verify.py`). **It has not been
  booted on physical hardware by its maintainer.** The recipe is the one documented in
  [`openwrt/openwrt` PR #2623](https://github.com/openwrt/openwrt/pull/2623) and used by other
  C20 v5 owners.
* The image only touches the `factory-uboot`, `boot` and `firmware` flash regions. Your MAC address
  and radio calibration (`rom`, `romfile`, `radio`, `config`) are left alone.
* Not affiliated with TP-Link or the OpenWrt project. TP-Link and Archer are trademarks of their
  owners; OpenWrt is a separate open-source project.
