#!/usr/bin/env python3
"""Minimal read-only TFTP server for TP-Link recovery flashing.

Serves files from the current directory. The router pulls "tp_recovery.bin"
from 192.168.0.66 while booting with the reset button held.

Usage:
    sudo python3 tftp-serve.py              # bind 0.0.0.0:69, serve .
    sudo python3 tftp-serve.py --bind 192.168.0.66 --dir .

Needs root (or CAP_NET_BIND_SERVICE) for port 69.
"""
import argparse, os, socket, struct, sys, time

OP_RRQ, OP_WRQ, OP_DATA, OP_ACK, OP_ERROR, OP_OACK = 1, 2, 3, 4, 5, 6
BLKSIZE = 512


def log(*a):
    print(time.strftime("[%H:%M:%S]"), *a, flush=True)


def send_data(sock, addr, block, payload, opts):
    pkt = struct.pack("!HH", OP_DATA, block) + payload
    for _ in range(5):
        sock.sendto(pkt, addr)
        sock.settimeout(2.0)
        try:
            resp, peer = sock.recvfrom(2048)
        except socket.timeout:
            continue
        if peer[1] != addr[1] or len(resp) < 4:
            continue
        op = struct.unpack("!H", resp[:2])[0]
        if op == OP_ERROR:
            raise RuntimeError(f"client error: {resp[4:-1].decode(errors='replace')}")
        if op == OP_ACK and struct.unpack("!H", resp[2:4])[0] == block:
            return
    raise RuntimeError(f"no ACK for block {block}")


def handle(root, req, addr, main_sock):
    op = struct.unpack("!H", req[:2])[0]
    if op != OP_RRQ:
        main_sock.sendto(struct.pack("!HH", OP_ERROR, 4) + b"only RRQ\0", addr)
        return
    parts = req[2:].split(b"\0")
    fname = parts[0].decode(errors="replace")
    opts = {parts[i].decode().lower(): parts[i + 1].decode()
            for i in range(2, len(parts) - 1, 2)}
    path = os.path.realpath(os.path.join(root, os.path.basename(fname)))
    log(f"RRQ from {addr[0]}:{addr[1]}  '{fname}'  opts={opts or 'none'}")

    if not path.startswith(os.path.realpath(root)) or not os.path.isfile(path):
        log(f"  -> not found: {fname}")
        main_sock.sendto(struct.pack("!HH", OP_ERROR, 1) + b"File not found\0", addr)
        return

    blksize = BLKSIZE
    oack = []
    if "blksize" in opts:
        try:
            blksize = max(8, min(65464, int(opts["blksize"])))
            oack += [b"blksize", str(blksize).encode()]
        except ValueError:
            pass

    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind(("", 0))
    s.settimeout(3.0)
    size = os.path.getsize(path)
    log(f"  -> serving {size} bytes, blksize={blksize}")

    try:
        if oack:
            pkt = struct.pack("!HH", OP_OACK, 0) + b"\0".join(oack) + b"\0"
            for _ in range(5):
                s.sendto(pkt, addr)
                try:
                    resp, _ = s.recvfrom(2048)
                except socket.timeout:
                    continue
                if struct.unpack("!H", resp[:2])[0] == OP_ACK and resp[2:4] == b"\0\0":
                    break
        with open(path, "rb") as fh:
            block = 1
            while True:
                chunk = fh.read(blksize)
                send_data(s, addr, block, chunk, opts)
                if len(chunk) < blksize:
                    break
                block = (block + 1) & 0xFFFF
        log(f"  -> transfer complete ({size} bytes)")
    except Exception as exc:
        log(f"  -> transfer failed: {exc}")
    finally:
        s.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bind", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=69)
    ap.add_argument("--dir", default=".")
    args = ap.parse_args()

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        sock.bind((args.bind, args.port))
    except PermissionError:
        sys.exit("Port 69 needs root. Re-run with sudo.")
    print(f"TFTP server on {args.bind}:{args.port}, root={os.path.realpath(args.dir)}")
    print("Power on the router with RESET held; Ctrl-C to stop.\n")
    while True:
        try:
            req, addr = sock.recvfrom(2048)
        except KeyboardInterrupt:
            break
        try:
            handle(args.dir, req, addr, sock)
        except Exception as exc:
            print("error:", exc)


if __name__ == "__main__":
    main()
