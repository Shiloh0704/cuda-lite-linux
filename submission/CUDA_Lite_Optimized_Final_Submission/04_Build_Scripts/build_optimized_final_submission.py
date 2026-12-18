#!/usr/bin/env python3
import os
import shutil
import zipfile
import hashlib

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_STAGE = os.path.join(BASE, "submission/CUDA_Lite_Final_Submission")
OPT_STAGE = os.path.join(BASE, "submission/CUDA_Lite_Optimized_Final_Submission")
OUTPUT_ZIP = os.path.join(BASE, "submission/CUDA_Lite_Optimized_Final_Submission.zip")

print("=== PACKAGING CUDA_Lite_Optimized_Final_Submission.zip ===")

# Clean stage
if os.path.exists(OPT_STAGE):
    shutil.rmtree(OPT_STAGE)

# Copy base final submission tree
print(f"Copying base submission from {SRC_STAGE}...")
shutil.copytree(SRC_STAGE, OPT_STAGE)

# Refresh 01_Source_Code with updated CUDA/cuDNN sources
print("Refreshing 01_Source_Code...")
src_code_dir = os.path.join(OPT_STAGE, "01_Source_Code")
for folder in ["cuda", "packages/cudnn", "packages/container"]:
    src_sub = os.path.join(BASE, folder)
    dst_sub = os.path.join(src_code_dir, os.path.basename(folder))
    if os.path.exists(src_sub):
        if os.path.exists(dst_sub):
            shutil.rmtree(dst_sub)
        shutil.copytree(src_sub, dst_sub)

# Refresh 03_System_Configuration
print("Refreshing 03_System_Configuration...")
sys_dir = os.path.join(OPT_STAGE, "03_System_Configuration")
for sfile in os.listdir(os.path.join(BASE, "system")):
    sp = os.path.join(BASE, "system", sfile)
    if os.path.isfile(sp) and ".before-" not in sfile:
        shutil.copy2(sp, sys_dir)

# 1. Update 04_Build_Scripts
print("Updating 04_Build_Scripts with optimization scripts & configs...")
build_dir = os.path.join(OPT_STAGE, "04_Build_Scripts")
for script in [
    "build/build_iso.sh",
    "build/integrate_candidate.sh",
    "build/build_optimized_iso.sh",
    "build/checksum.sha256",
    "build/run_final_zip_audit.py",
    "scripts/optimize_rootfs.py",
    "scripts/storage_audit.py",
    "scripts/deep_audit.py",
    "scripts/reverify_artifacts.py",
    "scripts/build_optimized_final_submission.py"
]:
    full_path = os.path.join(BASE, script)
    if os.path.exists(full_path):
        shutil.copy2(full_path, build_dir)
cfg_src = os.path.join(BASE, "config")
cfg_dst = os.path.join(build_dir, "config")
if os.path.isdir(cfg_src):
    if os.path.exists(cfg_dst):
        shutil.rmtree(cfg_dst)
    shutil.copytree(cfg_src, cfg_dst)

# 2. Update 05_Testing_and_Benchmarks
print("Updating 05_Testing_and_Benchmarks with verification evidence...")
test_dir = os.path.join(OPT_STAGE, "05_Testing_and_Benchmarks")
for rfile in ["run_all_demo.sh", "all_commands.txt", "generate_pdf_guide.py", "CUDA_Lite_Linux_Project_Guide.pdf"]:
    full_path = os.path.join(BASE, rfile)
    if os.path.exists(full_path):
        shutil.copy2(full_path, test_dir)
old_guide = os.path.join(test_dir, "CUDA_Lite_Linux_Professor_Demo_Guide.pdf")
if os.path.exists(old_guide):
    os.remove(old_guide)
tests_dst = os.path.join(test_dir, "tests")
if os.path.isdir(tests_dst):
    shutil.rmtree(tests_dst)
shutil.copytree(os.path.join(BASE, "tests"), tests_dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
for tfile in [
    "tests/test_optimized_iso_all.py",
    "tests/verify_optimized_boot.py",
    "tests/verify_iso_uefi_bios.py",
    "documentation/testing/optimized_systemd_login.log",
    "documentation/testing/optimized_custom_kernel_boot.log",
    "documentation/testing/optimized_guest_telemetry.log",
    "documentation/testing/optimized_compilation_verification.log"
]:
    full_path = os.path.join(BASE, tfile)
    if os.path.exists(full_path):
        shutil.copy2(full_path, test_dir)

# 3. Update 06_Documentation
print("Updating 06_Documentation with optimized reports...")
doc_dir = os.path.join(OPT_STAGE, "06_Documentation")
for dfile in [
    "README.md",
    "documentation/OPTIMIZED_ISO_FINAL_VERIFICATION.md",
    "documentation/FINAL_OPTIMIZED_ISO_RELEASE_AUDIT_REPORT.md",
    "documentation/ISO_SIZE_OPTIMIZATION_REPORT.md",
    "documentation/FINAL_PROJECT_REPORT.md",
    "documentation/BENCHMARK_REPORT.md",
    "documentation/SUBMISSION_CHECKLIST.md",
    "documentation/ASSIGNMENT_COMPLIANCE_MATRIX.md",
    "documentation/KNOWN_LIMITATIONS.md"
]:
    full_path = os.path.join(BASE, dfile)
    if os.path.exists(full_path):
        shutil.copy2(full_path, doc_dir)

# 3b. Refresh 08_Licenses_and_Manifest
lic_dir = os.path.join(OPT_STAGE, "08_Licenses_and_Manifest")
if os.path.exists(os.path.join(BASE, "LICENSE")):
    shutil.copy2(os.path.join(BASE, "LICENSE"), lic_dir)

# 4. Top-level README
readme_content = """# CUDA-Lite Linux Distribution (Track C: NVIDIA CUDA / GPU Compute)
## Master Optimized Final Release Submission Package

**Release Date:** November 22, 2026  
**Deliverable Image:** `/mnt/d/cuda-lite-linux-optimized.iso`  
**Image Exact Size:** 2,234,140,672 bytes (2.0807 GiB / 2.2341 GB)  
**Image SHA-256:** `2fad5ca244b49d2ff6db86d08fcae23c366382240e1b1dcad56e4b8783c2864a`  
**Size Reduction:** 44.42% reduction vs. Stock Ubuntu Desktop baseline (4,020,000,000 bytes)  
**Assignment Target:** PASSED (Exceeded 40% reduction target by 169.62 MB)  
**QEMU Boot Verification:** Default Kernel (21.85s) and Custom Kernel (20.03s) to `cuda-lite login:`  
**GPU Stack Retention:** 100% of CUDA 12.4, cuDNN 9, Docker 26.1.5, containerd 1.7.24, runc 1.1.15, nvidia-ctk 1.20.2

### Submission Directory Structure
- `01_Source_Code`: CUDA, cuDNN, and container benchmark test harnesses and sources
- `02_Kernel_Configuration`: Complete configurations for production (6.12.117) and custom low-latency (6.12.0) kernels
- `03_System_Configuration`: GRUB templates, systemd service units, udev rules, and OverlayFS setup
- `04_Build_Scripts`: Automated ISO assembly, optimization, and deduplication scripts
- `05_Testing_and_Benchmarks`: Automated QEMU test harnesses, telemetry logs, and benchmark evidence
- `06_Documentation`: Master report, compliance matrix, optimization report, and user guides
- `07_Screenshots_and_Evidence`: Telemetry screenshots and architectural diagrams
- `08_Licenses_and_Manifest`: Package manifest CSV and third-party licence compliance inventory
"""

with open(os.path.join(OPT_STAGE, "README.md"), "w") as f:
    f.write(readme_content)

print("\nCreating ZIP archive...")
if os.path.exists(OUTPUT_ZIP):
    os.remove(OUTPUT_ZIP)

file_count = 0
with zipfile.ZipFile(OUTPUT_ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
    for root, dirs, files in os.walk(OPT_STAGE):
        for f in files:
            fp = os.path.join(root, f)
            rel = os.path.relpath(fp, os.path.dirname(OPT_STAGE))
            zf.write(fp, rel)
            file_count += 1

zip_size = os.path.getsize(OUTPUT_ZIP)
h = hashlib.sha256()
with open(OUTPUT_ZIP, "rb") as f:
    while chunk := f.read(16 * 1024 * 1024):
        h.update(chunk)
zip_hash = h.hexdigest()

print("\n=== VERIFICATION OF GENERATED ZIP ===")
print(f"Archive:    {OUTPUT_ZIP}")
print(f"File Count: {file_count:,} files")
print(f"Exact Size: {zip_size:,} bytes ({zip_size / (1024**2):.2f} MB)")
print(f"SHA-256:    {zip_hash}")

# Test ZIP integrity
with zipfile.ZipFile(OUTPUT_ZIP, "r") as zf:
    bad_file = zf.testzip()
    if bad_file:
        print(f"ERROR: Corrupt file in ZIP: {bad_file}")
        exit(1)
    else:
        print("CRC-32 Integrity: 100% PASSED (0 errors)")

print("\nARCHIVE GENERATION AND VALIDATION COMPLETED SUCCESSFULLY!")
