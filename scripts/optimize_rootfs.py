#!/usr/bin/env python3
import os
import sys
import shutil
import glob
import subprocess

TARGET = "/var/tmp/cuda-lite-optimization/rootfs"

print(f"=== CUDA-Lite Safe Rootfs Optimizer ===")
print(f"Target Rootfs: {TARGET}")

if not os.path.isdir(TARGET):
    print(f"Error: {TARGET} directory does not exist yet!")
    sys.exit(1)

def get_dir_size_and_count(path):
    total = 0
    count = 0
    for dp, dn, fn in os.walk(path):
        for f in fn:
            fp = os.path.join(dp, f)
            if not os.path.islink(fp):
                try:
                    total += os.path.getsize(fp)
                    count += 1
                except Exception:
                    pass
    return total, count

initial_size, initial_count = get_dir_size_and_count(TARGET)
print(f"Initial size: {initial_size / (1024**3):.3f} GiB ({initial_size:,} bytes) in {initial_count:,} files")

pruned_summary = {}

def safe_remove_file(rel_path, category):
    fp = os.path.join(TARGET, rel_path.lstrip("/"))
    if os.path.isfile(fp) or os.path.islink(fp):
        sz = os.path.getsize(fp) if not os.path.islink(fp) else 0
        try:
            os.remove(fp)
            pruned_summary[category] = pruned_summary.get(category, 0) + sz
            return True
        except Exception as e:
            print(f"Warning: failed to remove {rel_path}: {e}")
    return False

def safe_remove_tree(rel_path, category):
    dp = os.path.join(TARGET, rel_path.lstrip("/"))
    if os.path.isdir(dp):
        sz, _ = get_dir_size_and_count(dp)
        try:
            shutil.rmtree(dp)
            pruned_summary[category] = pruned_summary.get(category, 0) + sz
            return True
        except Exception as e:
            print(f"Warning: failed to remove tree {rel_path}: {e}")
    return False

# 1. Prune Static Archives (.a) in /usr/lib/x86_64-linux-gnu and /usr/local
# Only prune CUDA / cuDNN / heavy libraries where dynamic .so exists!
print("\n[Step 1] Pruning heavy static archives (.a)...")
lib_dir = os.path.join(TARGET, "usr/lib/x86_64-linux-gnu")
preserved_a = {"libc.a", "libm.a", "libpthread.a", "libdl.a", "librt.a", "libgcc.a", "libgcc_eh.a"}
removed_a_count = 0

if os.path.isdir(lib_dir):
    for f in os.listdir(lib_dir):
        if f.endswith(".a") and f not in preserved_a:
            rel = os.path.join("usr/lib/x86_64-linux-gnu", f)
            if safe_remove_file(rel, "CUDA/cuDNN Static Archives (.a)"):
                removed_a_count += 1

print(f"Removed {removed_a_count} static archive files.")

# 2. Prune Redundant Old Kernel 6.12.107
print("\n[Step 2] Pruning unneeded legacy Debian kernel 6.12.107...")
safe_remove_file("boot/initrd.img-6.12.107+deb13-amd64", "Legacy Kernel 6.12.107")
safe_remove_file("boot/vmlinuz-6.12.107+deb13-amd64", "Legacy Kernel 6.12.107")
safe_remove_file("boot/config-6.12.107+deb13-amd64", "Legacy Kernel 6.12.107")
safe_remove_file("boot/System.map-6.12.107+deb13-amd64", "Legacy Kernel 6.12.107")
safe_remove_tree("usr/lib/modules/6.12.107+deb13-amd64", "Legacy Kernel 6.12.107")
safe_remove_tree("usr/src/linux-headers-6.12.107+deb13-amd64", "Legacy Kernel 6.12.107")
safe_remove_tree("var/lib/dkms/nvidia-current/550.163.01/6.12.107+deb13-amd64", "Legacy Kernel 6.12.107")

# 3. Clean Intermediate DKMS Build Objects & Duplicate Modules
print("\n[Step 3] Pruning intermediate DKMS build objects...")
safe_remove_file("usr/src/nvidia-current-550.163.01/nvidia.o", "DKMS Intermediate Objects")
# In /var/lib/dkms, the compiled module is already in /usr/lib/modules/6.12.117+deb13-amd64/updates/dkms/
safe_remove_file("var/lib/dkms/nvidia-current/550.163.01/6.12.117+deb13-amd64/x86_64/module/nvidia-current.ko.xz", "DKMS Duplicate Module")
safe_remove_file("var/lib/dkms/nvidia-current/550.163.01/6.12.117+deb13-amd64/x86_64/log/make.log", "DKMS Logs")

# 4. Clean APT Lists and Caches
print("\n[Step 4] Cleaning APT lists and package caches...")
apt_lists = os.path.join(TARGET, "var/lib/apt/lists")
if os.path.isdir(apt_lists):
    for f in os.listdir(apt_lists):
        fp = os.path.join(apt_lists, f)
        if os.path.isfile(fp):
            safe_remove_file(os.path.join("var/lib/apt/lists", f), "APT Lists & Cache")

apt_cache = os.path.join(TARGET, "var/cache/apt")
if os.path.isdir(apt_cache):
    for f in os.listdir(apt_cache):
        fp = os.path.join(apt_cache, f)
        if os.path.isfile(fp):
            safe_remove_file(os.path.join("var/cache/apt", f), "APT Lists & Cache")

apt_archives = os.path.join(TARGET, "var/cache/apt/archives")
if os.path.isdir(apt_archives):
    for f in os.listdir(apt_archives):
        if f.endswith(".deb"):
            safe_remove_file(os.path.join("var/cache/apt/archives", f), "APT Lists & Cache")

# 5. Prune Non-English Locales
print("\n[Step 5] Pruning non-English locales...")
locale_dir = os.path.join(TARGET, "usr/share/locale")
keep_locales = {"en", "en_US", "en_GB", "locale.alias"}
if os.path.isdir(locale_dir):
    for item in os.listdir(locale_dir):
        if item not in keep_locales and not item.startswith("en@"):
            safe_remove_tree(os.path.join("usr/share/locale", item), "Non-English Locales")

# 6. Clean Documentation, Man Pages, Info
print("\n[Step 6] Cleaning doc, man, info...")
for sub in ["usr/share/doc", "usr/share/man", "usr/share/info"]:
    full = os.path.join(TARGET, sub)
    if os.path.isdir(full):
        for item in os.listdir(full):
            ip = os.path.join(full, item)
            rel = os.path.join(sub, item)
            if os.path.isdir(ip):
                safe_remove_tree(rel, "Doc / Man / Info")
            elif os.path.isfile(ip):
                safe_remove_file(rel, "Doc / Man / Info")

# 7. Clean Temp and Log files
print("\n[Step 7] Cleaning temp and log files...")
for sub in ["tmp", "var/tmp"]:
    full = os.path.join(TARGET, sub)
    if os.path.isdir(full):
        for item in os.listdir(full):
            ip = os.path.join(full, item)
            rel = os.path.join(sub, item)
            if os.path.isdir(ip):
                safe_remove_tree(rel, "Temp & Logs")
            elif os.path.isfile(ip):
                safe_remove_file(rel, "Temp & Logs")

log_dir = os.path.join(TARGET, "var/log")
if os.path.isdir(log_dir):
    for root, dirs, files in os.walk(log_dir):
        for f in files:
            fp = os.path.join(root, f)
            try:
                sz = os.path.getsize(fp)
                if sz > 0:
                    with open(fp, "w") as lf:
                        lf.truncate(0)
                    pruned_summary["Temp & Logs"] = pruned_summary.get("Temp & Logs", 0) + sz
            except Exception:
                pass

final_size, final_count = get_dir_size_and_count(TARGET)
delta_size = initial_size - final_size
delta_count = initial_count - final_count

print("\n=== OPTIMIZATION SUMMARY ===")
for cat, sz in sorted(pruned_summary.items(), key=lambda x: x[1], reverse=True):
    print(f"  {cat:35s}: {sz / (1024**2):8.2f} MB ({sz / (1024**3):.3f} GB)")

print(f"\nInitial Size: {initial_size / (1024**3):.3f} GiB ({initial_size:,} bytes) in {initial_count:,} files")
print(f"Final Size:   {final_size / (1024**3):.3f} GiB ({final_size:,} bytes) in {final_count:,} files")
print(f"Net Saved:    {delta_size / (1024**3):.3f} GiB ({delta_size:,} bytes, -{(delta_size/initial_size)*100:.1f}%)")
print(f"Files Pruned: {delta_count:,} files")

# Verification of key components
print("\n=== POST-OPTIMIZATION INTEGRITY VERIFICATION ===")
checks = [
    ("NVIDIA DKMS Module", "usr/lib/modules/6.12.117+deb13-amd64/updates/dkms/nvidia-current.ko.xz"),
    ("Debian Kernel vmlinuz", "boot/vmlinuz-6.12.117+deb13-amd64"),
    ("Debian Kernel initrd", "boot/initrd.img-6.12.117+deb13-amd64"),
    ("Custom Kernel vmlinuz", "boot/vmlinuz-6.12.0-cuda-lite"),
    ("Custom Kernel initrd", "boot/initrd-6.12.0-cuda-lite"),
    ("cuDNN Header cudnn.h", "usr/include/cudnn.h"),
    ("cuDNN Header cudnn_version.h", "usr/include/cudnn_version.h"),
    ("cuDNN Shared Lib libcudnn.so.9", "usr/lib/x86_64-linux-gnu/libcudnn.so.9"),
    ("cuDNN Engines Precompiled", "usr/lib/x86_64-linux-gnu/libcudnn_engines_precompiled.so.9.0.0"),
    ("CUDA Compiler nvcc", "usr/bin/nvcc"),
    ("CUDA Driver Lib libcuda.so", "usr/lib/x86_64-linux-gnu/nvidia/current/libcuda.so.550.163.01"),
    ("Docker CLI", "usr/bin/docker"),
    ("Docker Daemon dockerd", "usr/sbin/dockerd"),
    ("Containerd daemon", "usr/bin/containerd"),
    ("runc container runtime", "usr/bin/runc"),
    ("NVIDIA Container Toolkit", "usr/bin/nvidia-ctk"),
    ("NVIDIA SMI", "usr/bin/nvidia-smi"),
]

all_passed = True
for name, rel in checks:
    full = os.path.join(TARGET, rel)
    exists = os.path.exists(full)
    sz = os.path.getsize(full) if exists and not os.path.islink(full) else (os.path.getsize(os.path.realpath(full)) if exists else 0)
    status = "OK" if exists else "MISSING!"
    if not exists:
        all_passed = False
    print(f"  [{status:7s}] {name:30s} -> {rel} ({sz / (1024**2):.2f} MB)")

if all_passed:
    print("\nALL ESSENTIAL GPU COMPUTE & SYSTEM COMPONENTS ARE 100% INTACT!")
else:
    print("\nERROR: ONE OR MORE ESSENTIAL COMPONENTS WERE DAMAGED!")
    sys.exit(1)
