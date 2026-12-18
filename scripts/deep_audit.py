#!/usr/bin/env python3
import os
import sys
import hashlib
from collections import defaultdict

ROOT = "/var/tmp/cuda-lite-candidate-build/rootfs"

print(f"=== DEEP AUDIT OF {ROOT} ===")

# 1. Static archives (.a)
a_files = []
# 2. Kernel modules
mod_files = defaultdict(int)
# 3. /boot files
boot_files = []
# 4. Doc / Man / Locale
doc_man_locale = defaultdict(int)
# 5. Apt caches
apt_files = []

for dp, dn, fn in os.walk(ROOT):
    for f in fn:
        fp = os.path.join(dp, f)
        if os.path.islink(fp):
            continue
        try:
            sz = os.path.getsize(fp)
            rel = os.path.relpath(fp, ROOT)
            if f.endswith(".a"):
                a_files.append((sz, rel))
            if rel.startswith("usr/lib/modules") or rel.startswith("lib/modules"):
                kver = rel.split("/")[3] if len(rel.split("/")) > 3 else "other"
                mod_files[kver] += sz
            if rel.startswith("boot/"):
                boot_files.append((sz, rel))
            if rel.startswith("usr/share/doc/"):
                doc_man_locale["doc"] += sz
            elif rel.startswith("usr/share/man/"):
                doc_man_locale["man"] += sz
            elif rel.startswith("usr/share/locale/"):
                lang = rel.split("/")[3] if len(rel.split("/")) > 3 else "other"
                doc_man_locale[f"locale_{lang}"] += sz
            if "var/lib/apt" in rel or "var/cache/apt" in rel:
                apt_files.append((sz, rel))
        except Exception:
            pass

print("\n--- 1. STATIC ARCHIVES (.a) ---")
a_files.sort(reverse=True)
print(f"Total .a files: {len(a_files)}, Total size: {sum(s for s, _ in a_files)/(1024*1024):.2f} MB")
for s, rel in a_files[:20]:
    print(f"  {s/(1024*1024):7.2f} MB  /{rel}")

print("\n--- 2. KERNEL MODULE DIRECTORIES ---")
for kver, sz in sorted(mod_files.items(), key=lambda x: x[1], reverse=True):
    print(f"  {kver:35s}: {sz/(1024*1024):7.2f} MB")

print("\n--- 3. /BOOT FILES ---")
boot_files.sort(reverse=True)
for s, rel in boot_files:
    print(f"  {s/(1024*1024):7.2f} MB  /{rel}")

print("\n--- 4. APT CACHE & LISTS ---")
print(f"Total APT files: {len(apt_files)}, Total size: {sum(s for s, _ in apt_files)/(1024*1024):.2f} MB")
apt_files.sort(reverse=True)
for s, rel in apt_files[:10]:
    print(f"  {s/(1024*1024):7.2f} MB  /{rel}")

print("\n--- 5. DOC / MAN / LOCALE ---")
print(f"  Documentation (/usr/share/doc): {doc_man_locale['doc']/(1024*1024):.2f} MB")
print(f"  Manual pages (/usr/share/man): {doc_man_locale['man']/(1024*1024):.2f} MB")
locale_non_en = sum(sz for k, sz in doc_man_locale.items() if k.startswith("locale_") and not k.startswith("locale_en"))
print(f"  Non-English locales: {locale_non_en/(1024*1024):.2f} MB")

# Check gcc versions
print("\n--- 6. GCC / COMPILER TOOLCHAIN ---")
for d in ["usr/lib/gcc", "usr/libexec/gcc"]:
    full = os.path.join(ROOT, d)
    if os.path.exists(full):
        for sub in os.listdir(full):
            subp = os.path.join(full, sub)
            # calculate size
            sz = sum(os.path.getsize(os.path.join(dp, f)) for dp, dn, fn in os.walk(subp) for f in fn if not os.path.islink(os.path.join(dp, f)))
            print(f"  /{d}/{sub}: {sz/(1024*1024):.2f} MB")
