#!/usr/bin/env python3
"""
Direct ISO Boot Verification (GRUB -> Linux -> systemd login) for both
Legacy BIOS (SeaBIOS) and UEFI (OVMF) without bypassing the ISO bootloader
via external -kernel / -initrd flags.
"""

import os
import sys
import time
import shutil
import pexpect

ISO_PATH = sys.argv[1] if len(sys.argv) > 1 else "/mnt/d/cuda-lite-linux-optimized.iso"
if not os.path.exists(ISO_PATH):
    print(f"ERROR: ISO not found at {ISO_PATH}")
    sys.exit(1)

OVMF_CANDIDATES = [
    "/usr/share/qemu/OVMF.fd",
    "/usr/share/OVMF/OVMF_CODE_4M.fd",
]
ovmf_path = next((p for p in OVMF_CANDIDATES if os.path.exists(p)), None)

use_kvm = os.path.exists("/dev/kvm") and os.access("/dev/kvm", os.R_OK | os.W_OK)
accel = "-enable-kvm -cpu host" if use_kvm else "-accel tcg -cpu max"
timeout_sec = 150 if use_kvm else 300

def run_boot_test(label, extra_args):
    print(f"\n=== Direct ISO Boot Test: {label} ===")
    print(f"ISO: {ISO_PATH} | Accel: {accel}")
    cmd = (
        f"qemu-system-x86_64 {accel} {extra_args} "
        f"-m 2048 -smp 2 -cdrom '{ISO_PATH}' -boot d "
        f"-nographic -serial mon:stdio -no-reboot"
    )
    t0 = time.time()
    child = pexpect.spawn("/bin/bash", ["-c", cmd], timeout=timeout_sec, encoding="utf-8")
    child.logfile = sys.stdout
    try:
        idx = child.expect(["cuda-lite login:", pexpect.TIMEOUT, pexpect.EOF])
        elapsed = time.time() - t0
        if idx == 0:
            print(f"\n[PASS] {label} booted directly from ISO to login prompt in {elapsed:.2f}s")
            return True, elapsed
        print(f"\n[FAIL] {label} did not reach login prompt within {elapsed:.2f}s")
        return False, elapsed
    finally:
        child.close(force=True)

results = []
results.append(("BIOS (SeaBIOS)", *run_boot_test("Legacy BIOS (SeaBIOS)", "")))

if ovmf_path:
    if ovmf_path.endswith("OVMF_CODE_4M.fd"):
        uefi_arg = f"-drive if=pflash,format=raw,readonly=on,file={ovmf_path}"
    else:
        uefi_arg = f"-bios {ovmf_path}"
    results.append(("UEFI (OVMF)", *run_boot_test("UEFI (OVMF)", uefi_arg)))
else:
    print("\n[SKIP] UEFI OVMF firmware not found on host.")

print("\n=================================================================")
print("  DIRECT ISO BOOT VERIFICATION SUMMARY")
print("=================================================================")
all_ok = True
for name, ok, dt in results:
    status = f"PASS ({dt:.2f}s)" if ok else f"FAIL ({dt:.2f}s)"
    print(f"  {name:25s}: {status}")
    if not ok:
        all_ok = False
print("=================================================================")
sys.exit(0 if all_ok else 1)
