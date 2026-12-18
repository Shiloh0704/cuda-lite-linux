#!/usr/bin/env python3
import os
import sys
import hashlib
from collections import defaultdict

ROOT = "/var/tmp/cuda-lite-candidate-build/rootfs"

print(f"Auditing rootfs at: {ROOT}")
if not os.path.isdir(ROOT):
    print(f"Error: {ROOT} does not exist!")
    sys.exit(1)

dir_sizes = defaultdict(int)
file_list = []
ext_sizes = defaultdict(int)
ext_counts = defaultdict(int)

# Specific component accounting
components = {
    "cuda_usr_local": 0,
    "cudnn_libs": 0,
    "docker_containerd": 0,
    "boot_kernels": 0,
    "usr_share_doc": 0,
    "usr_share_man": 0,
    "usr_share_locale": 0,
    "apt_lists_cache": 0,
    "lib_modules": 0,
    "static_archives_a": 0,
    "firmware": 0
}

total_size = 0
file_count = 0

for dirpath, dirnames, filenames in os.walk(ROOT):
    for f in filenames:
        fp = os.path.join(dirpath, f)
        try:
            st = os.lstat(fp)
            if not os.path.islink(fp):
                sz = st.st_size
                total_size += sz
                file_count += 1
                file_list.append((sz, fp))
                
                ext = os.path.splitext(f)[1].lower()
                ext_sizes[ext] += sz
                ext_counts[ext] += 1
                
                # Check categories
                rel = os.path.relpath(fp, ROOT)
                if rel.startswith("usr/local/cuda"):
                    components["cuda_usr_local"] += sz
                if "cudnn" in f.lower():
                    components["cudnn_libs"] += sz
                if any(x in rel for x in ["docker", "containerd", "runc", "nvidia-container"]):
                    components["docker_containerd"] += sz
                if rel.startswith("boot/"):
                    components["boot_kernels"] += sz
                if rel.startswith("usr/share/doc/"):
                    components["usr_share_doc"] += sz
                if rel.startswith("usr/share/man/"):
                    components["usr_share_man"] += sz
                if rel.startswith("usr/share/locale/"):
                    components["usr_share_locale"] += sz
                if "var/lib/apt" in rel or "var/cache/apt" in rel:
                    components["apt_lists_cache"] += sz
                if rel.startswith("usr/lib/modules") or rel.startswith("lib/modules"):
                    components["lib_modules"] += sz
                if f.endswith(".a"):
                    components["static_archives_a"] += sz
                if "firmware" in rel:
                    components["firmware"] += sz

                p = dirpath
                while p.startswith(ROOT):
                    dir_sizes[p] += sz
                    p = os.path.dirname(p)
        except Exception as e:
            pass

file_list.sort(key=lambda x: x[0], reverse=True)

print(f"\nTotal Rootfs Size: {total_size / (1024**3):.3f} GiB ({total_size:,} bytes) in {file_count:,} files")

print("\n=== COMPONENT BREAKDOWN ===")
for comp, sz in sorted(components.items(), key=lambda x: x[1], reverse=True):
    print(f"  {comp:25s}: {sz / (1024**2):8.2f} MB ({sz / (1024**3):.3f} GB)")

print("\n=== TOP 35 LARGEST DIRECTORIES ===")
sorted_dirs = sorted(dir_sizes.items(), key=lambda x: x[1], reverse=True)
for d, s in sorted_dirs[:35]:
    rel = os.path.relpath(d, ROOT)
    print(f"  /{rel:50s}: {s / (1024**2):8.2f} MB")

print("\n=== TOP 60 LARGEST FILES ===")
for s, fp in file_list[:60]:
    rel = os.path.relpath(fp, ROOT)
    print(f"  {s / (1024**2):8.2f} MB  /{rel}")

print("\n=== FILE EXTENSIONS BREAKDOWN (TOP 15) ===")
sorted_exts = sorted(ext_sizes.items(), key=lambda x: x[1], reverse=True)
for ext, sz in sorted_exts[:15]:
    name = ext if ext else "[no ext]"
    print(f"  {name:15s}: {sz / (1024**2):8.2f} MB in {ext_counts[ext]:,} files")
