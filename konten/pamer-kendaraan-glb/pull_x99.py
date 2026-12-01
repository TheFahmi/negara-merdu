#!/usr/bin/env python3
"""Tarik file biner dari X99 (sandbox -> Oracle -> X99) tanpa lewat output teks.
Pakai: pull_x99.py <path_remote> <path_lokal>"""
import subprocess, sys

VPS = ["ssh", "-i", "/home/hatch/.ssh/tunnel_key",
       "-o", "ProxyCommand=/home/hatch/workspace/cloudflared/proxy_cmd.py 140.245.124.194 22",
       "-o", "ConnectTimeout=25", "-o", "StrictHostKeyChecking=no",
       "ubuntu@140.245.124.194"]
X99 = "ssh -o ConnectTimeout=20 -o StrictHostKeyChecking=no root@100.75.143.43 "

remote, local = sys.argv[1], sys.argv[2]
import shlex
r = subprocess.run(VPS + [X99 + shlex.quote("cat " + shlex.quote(remote))],
                   capture_output=True, timeout=300)
if r.returncode != 0:
    sys.stderr.write(r.stderr.decode(errors="replace")[-500:])
    sys.exit(1)
open(local, "wb").write(r.stdout)
print(local, len(r.stdout), "bytes")
