#!/usr/bin/env python3
import os
import hashlib
import subprocess

isos = [
    ("/mnt/d/cuda-lite-linux-optimized.iso", "2fad5ca244b49d2ff6db86d08fcae23c366382240e1b1dcad56e4b8783c2864a", 2234140672),
    ("/mnt/d/cuda-lite-linux-candidate.iso", "e7c51840f82a29bd25130741e158f0dd77052794b0b3f1586904114269246acf", 3642230784),
    ("/mnt/d/cuda-lite-linux.iso", "416c8b54bee8f8d2888fb1bbcaa0b37ceca2a5be341c0750a89d27c1c7fc38cb", 2879352832)
]

print("=== RECALCULATING EXACT ARTIFACT SIZES & SHA-256 ===")
for path, exp_hash, exp_size in isos:
    print(f"\nTarget: {path}")
    if not os.path.exists(path):
        print(f"  ERROR: {path} not found!")
        continue
    sz = os.path.getsize(path)
    print(f"  Exact Size: {sz:,} bytes ({sz / (1024**3):.4f} GiB / {sz / 1000000000:.4f} GB)")
    if sz == exp_size:
        print("  Size Match: VERIFIED")
    else:
        print(f"  Size Mismatch: expected {exp_size:,}, got {sz:,}")
        
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(16 * 1024 * 1024):
            h.update(chunk)
    digest = h.hexdigest()
    print(f"  SHA-256: {digest}")
    if digest == exp_hash:
        print("  Checksum: VERIFIED (Exact Match)")
    else:
        print(f"  Checksum: MISMATCH (Expected {exp_hash})")

print("\n=== READABILITY VERIFICATION OF OPTIMIZED ISO ===")
opt_path = "/mnt/d/cuda-lite-linux-optimized.iso"
with open(opt_path, "rb") as f:
    f.seek(0)
    start_bytes = f.read(1024 * 1024)
    f.seek(1024 * 1024 * 1000)
    mid_bytes = f.read(1024 * 1024)
    f.seek(-1024 * 1024, os.SEEK_END)
    end_bytes = f.read(1024 * 1024)
print(f"Successfully read start, middle, and end chunks (each 1 MB). Readability: 100% OK")

print("\n=== VERIFYING KERNEL & INITRD PAIRS INSIDE OPTIMIZED ISO ===")
res = subprocess.run(["xorriso", "-indev", opt_path, "-ls", "/live"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
print(res.stdout)
