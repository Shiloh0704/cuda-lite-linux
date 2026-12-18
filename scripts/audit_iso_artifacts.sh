#!/bin/bash
set -euo pipefail

echo "=== 1. ARTIFACT AUDIT ==="
for iso in /mnt/d/cuda-lite-linux.iso /mnt/d/cuda-lite-linux-candidate.iso /mnt/d/cuda-lite-linux-optimized.iso; do
    echo "--- $iso ---"
    ls -l "$iso"
    BYTES=$(stat -c%s "$iso")
    GIB=$(awk "BEGIN {printf \"%.4f\", $BYTES / 1073741824}")
    GB=$(awk "BEGIN {printf \"%.4f\", $BYTES / 1000000000}")
    echo "Size: $BYTES bytes ($GIB GiB / $GB GB)"
    sha256sum "$iso"
done

echo ""
echo "=== 2. BOOT STRUCTURE INSPECTION ==="
file /mnt/d/cuda-lite-linux-optimized.iso
echo ""
fdisk -l /mnt/d/cuda-lite-linux-optimized.iso

echo ""
echo "=== 3. ISO READABILITY CHECK ==="
dd if=/mnt/d/cuda-lite-linux-optimized.iso of=/dev/null bs=10M count=10 status=progress
echo "ISO Header & first 100MB read: SUCCESS"

echo ""
echo "=== 4. ISO CONTENTS VERIFICATION (via 7z/isoinfo) ==="
7z l /mnt/d/cuda-lite-linux-optimized.iso | grep -E 'boot|live|vmlinuz|initrd|squashfs|grub.cfg'
