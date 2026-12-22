"""Read data that collect.js drew on screen:  python3 check/read_grid.py OUT.json SCREENSHOT.jpg [SCREENSHOT.jpg ...]   (one per part, any order, full size)"""
import json, struct, sys, zlib
import numpy as np
from PIL import Image
parts = {}
for f in sys.argv[2:]:
    a = np.asarray(Image.open(f).convert("L")).astype(int); H, W = a.shape; gw, gh = (W - 16) // 4, (H - 16) // 4
    cells = a[8:8 + gh * 4, 8:8 + gw * 4].reshape(gh, 4, gw, 4)[:, 1:3, :, 1:3].mean((1, 3)); b = np.packbits((cells < 128).astype(np.uint8).ravel()).tobytes()
    total, i, n, size, crc = struct.unpack(">IBBHI", b[:12]); p = b[12:12 + size]
    if zlib.crc32(p) & 0xffffffff != crc: sys.exit(f"{f}: damaged, take that screenshot again at full size")
    parts[i] = p
missing = [i for i in range(n) if i not in parts]
if missing: sys.exit(f"missing parts {missing}")
d = json.loads(zlib.decompress(b"".join(parts[i] for i in range(n)))); json.dump(d, open(sys.argv[1], "w"), ensure_ascii=False); print(sys.argv[1], len(d))
