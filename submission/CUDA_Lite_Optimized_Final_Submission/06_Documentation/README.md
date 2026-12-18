# CUDA-Lite Linux

**Application-Specific Linux Distribution for NVIDIA CUDA/GPU Computing**  
*Track C: University Embedded & Specialized Operating Systems Project*

CUDA-Lite Linux is an application-specific, minimal, reproducible, and bootable Linux operating system engineered specifically for high-throughput, low-latency GPU computing on NVIDIA Ada Lovelace hardware (NVIDIA GeForce RTX 4050).

---

## Key Achievements
* **44.42% ISO Size Reduction (Optimized Final Release)**: **2.08 GiB** (`2,234,140,672` bytes / `2.2341 GB`) bootable hybrid BIOS/UEFI ISO embedding full NVIDIA DKMS `550.163.01` drivers, GSP firmware, CUDA Toolkit `12.4.131`, cuBLAS, **cuDNN 9.0.0**, **Docker 26.1.5**, **containerd 1.7.24**, **runc 1.1.15**, and **NVIDIA Container Toolkit 1.20.2** — beating the 40% reduction target (`2.412 GB` ceiling vs. `4.020 GB` stock Ubuntu 24.04 Desktop) by `169.62 MB`.
* **Minimal Userland Footprint**: Stripped X11/Wayland desktop environments, snapd, GNOME, and unneeded daemons (`267` core production packages; `441` total packages including full container/cuDNN stack, vs. `~1,780` on stock desktop), booting to `54 MB` active RAM in QEMU.
* **Dual-Kernel Architecture**: Official Debian 13 (Trixie) Linux `6.12.117+deb13-amd64` kernel with prebuilt NVIDIA DKMS modules as default, plus compiled custom low-latency `6.12.0-cuda-lite` kernel (`10,985,984` bytes, `-9.74%` kernel binary size) selectable in GRUB.
* **Massive Compute Acceleration**: Measured up to **287.58x** raw kernel compute speedup and **57.39x** end-to-end acceleration (`1,029.01 GFLOPS` peak; fresh demonstration run measured **90.51x** raw / **38.81x** end-to-end acceleration at `794.71 GFLOPS`) on single-precision matrix multiplication over host CPU at $N=2048$, verified on physical RTX 4050 silicon via host WSL2 environment.
* **Numerical Verification**: Validated FP32 accuracy with maximum divergence of $3.43 \times 10^{-5}$ (< $1.0 \times 10^{-3}$ tolerance).
* **Tamper-Proof Reliability**: Immutable read-only SquashFS 4.0 (XZ + BCJ x86) root with volatile tmpfs OverlayFS and automated systemd GPU diagnostic startup.
* **Multi-Point Security Hardening**: ASLR enforcement (`randomize_va_space=2`), kernel pointer hiding (`kptr_restrict=2`), unprivileged eBPF disabling, TCP SYN flood mitigation, zero listening ports, and `0660` `video` group permissions on `/dev/nvidia*`.
* **Verified Dual-Boot Compatibility**: Verified bootable across both legacy BIOS (SeaBIOS) and modern UEFI (OVMF/EDK2) via GNU GRUB 2.14.

---

## Verified Artifact Details

| Artifact | Path | Exact Size | SHA-256 Checksum |
| :--- | :--- | :--- | :--- |
| **Optimized Final ISO (Primary)** | `/mnt/d/cuda-lite-linux-optimized.iso` | `2,234,140,672` B (`2.08 GiB` / `2.2341 GB`) | `2fad5ca244b49d2ff6db86d08fcae23c366382240e1b1dcad56e4b8783c2864a` |
| **Original Production ISO** | `/mnt/d/cuda-lite-linux.iso` | `2,879,352,832` B (`2.68 GiB` / `2.8794 GB`) | `416c8b54bee8f8d2888fb1bbcaa0b37ceca2a5be341c0750a89d27c1c7fc38cb` |
| **Candidate Extended ISO** | `/mnt/d/cuda-lite-linux-candidate.iso` | `3,642,230,784` B (`3.39 GiB` / `3.6422 GB`) | `e7c51840f82a29bd25130741e158f0dd77052794b0b3f1586904114269246acf` |
| **Master Final Submission ZIP** | `submission/CUDA_Lite_Optimized_Final_Submission.zip` | Curated 8-module archive | Audited by `build/run_final_zip_audit.py` |

* **Hardware-Aware Loading**: Dynamic udev rule (`99-nvidia.rules`) matching vendor `0x10de` and `71-nvidia-dev-permissions.rules` (`0660`, group `video`). Clean reach to `cuda-lite login:` in QEMU (`21.85s` Debian / `20.03s` custom kernel).
* **Base OS**: Debian 13 Trixie amd64 (`13.7`)
* **Live Kernels**: Linux `6.12.117+deb13-amd64` (default) & `6.12.0-cuda-lite` (custom low-latency)
* **Packaged Stack**: NVIDIA `550.163.01` (DKMS) + `firmware-nvidia-gsp`, CUDA `12.4.131`, cuDNN `9.0.0`, Docker `26.1.5`, containerd `1.7.24`, runc `1.1.15`, `nvidia-ctk` `1.20.2`

---

## Target Hardware Specifications

| Component | Target Specification |
| :--- | :--- |
| **GPU** | NVIDIA GeForce RTX 4050 Laptop GPU (Ada Lovelace, Compute 8.9 / `sm_89`) |
| **VRAM** | 6141 MiB (6 GB) GDDR6, 96-bit bus, ~192 GB/s theoretical peak bandwidth |
| **Host CPU** | 13th Gen Intel Core i5-13420H (8 Cores, 12 Threads) |
| **Host RAM** | 16 GB DDR4/DDR5 |
| **Driver & Toolchain** | NVIDIA Driver 550.163.01 (ISO) / 592.82 (WSL2 Host), CUDA Toolkit 12.4+ |

---

## Repository Structure

```
OS_Project/
├── build/                 # Reproducible ISO build, optimization, cleanup & ZIP audit scripts
│   ├── build_iso.sh       # Main 12-stage hybrid ISO builder
│   ├── integrate_candidate.sh  # cuDNN 9 + Docker/containerd + NVIDIA CTK integrator
│   ├── build_candidate_iso.sh  # Extended candidate ISO builder
│   ├── build_optimized_iso.sh  # High-density 44.42% reduction ISO builder
│   ├── clean.sh           # Chroot unmount and temporary workspace cleaner
│   ├── package_final_submission.sh # Master submission staging script
│   ├── run_final_zip_audit.py      # ZIP CRC32, structure & PDF integrity auditor
│   └── checksum.sha256    # Verified SHA-256 signatures for all ISOs
├── config/                # Centralized build configuration & GRUB template
│   ├── build.conf         # Distro, kernel, driver, SquashFS & ISO parameters
│   └── grub.cfg.template  # Dual-kernel BIOS/UEFI GRUB 2.14 template
├── kernel/                # Stock & custom kernel configs, bzImage/initrd & build logs
│   ├── config-6.12.117+deb13-amd64 # Stock Debian kernel config
│   ├── custom/            # Compiled 6.12.0-cuda-lite bzImage, initrd & System.map
│   ├── configs/           # Tailoring scripts & config deltas
│   └── analysis.md        # Quantitative kernel size & boot-time analysis
├── packages/              # Package manifests, cuDNN 9, container runtime & licensing
│   ├── package_manifest.txt # Top-level curated package groups (267 core / 441 full)
│   ├── exclusions.txt     # Justifications for excluded stock bloat
│   ├── licence_inventory.md # Open-source & NVIDIA EULA license compliance
│   ├── cudnn/             # cuDNN 9 installer & C++ test suite (test_cudnn.cpp)
│   └── container/         # Docker/containerd/CTK configs & test_gpu_container.sh
├── cuda/                  # Primary CUDA demonstration suite
│   ├── device_query.cu    # Hardware & compute capability enumerator
│   ├── matrix_mul.cu      # CPU vs GPU matrix multiplication benchmark
│   ├── Makefile           # Optimized build script targeting sm_89 / sm_86
│   └── README.md          # Benchmark compilation and execution guide
├── system/                # Systemd services, udev rules, OverlayFS & security hardening
│   ├── cuda-lite-autostart.service     # Boot autostart unit for GPU benchmark
│   ├── cuda-lite-startup.sh            # Hardware-aware startup diagnostic script
│   ├── nvidia-cdi-refresh-override.conf# Hardware guard skipping CDI refresh in VMs
│   ├── fstab.overlay                   # Volatile /var/log tmpfs configuration
│   ├── tmp-mount.conf                  # Hardened systemd tmp.mount drop-in for /tmp
│   ├── 99-nvidia.rules                 # Dynamic udev rule for NVIDIA PCI vendor 0x10de
│   ├── 71-nvidia-dev-permissions.rules # 0660 video-group GPU device permissions
│   ├── hardening.conf                  # Sysctl kernel security parameters
│   └── README.md                       # Architectural documentation
├── benchmarks/            # Benchmark scripts & raw telemetry
│   ├── run_benchmarks.sh  # Automated benchmark suite runner
│   └── results/           # Benchmark outputs, telemetry logs & CSVs
├── tests/                 # Verification & validation suite
│   ├── test_boot.sh       # QEMU BIOS/UEFI boot test (--optimized / --uefi)
│   ├── verify_iso_uefi_bios.py # Automated direct-ISO BIOS + UEFI boot test
│   ├── verify_optimized_boot.py # Optimized ISO guest & dual-kernel verification
│   ├── test_optimized_iso_all.py # Full 3-stage optimized ISO verification suite
│   ├── test_cuda.sh       # End-to-end CUDA driver & compute test
│   └── test_hardening.sh  # Security sysctl audit script
├── scripts/               # Rootfs optimization, storage audit & submission packagers
├── documentation/         # Academic reports, checklists, audit logs & figures
├── CUDA_Lite_Linux_Project_Guide.pdf # Formatted quick-reference & demo PDF guide
├── LICENSE                # Multi-component license overview (MIT / GPL / NVIDIA EULA)
└── README.md              # Project overview & quickstart guide
```

---

## Quickstart Guide

### 1. Build & Run the CUDA & cuDNN Applications
```bash
cd cuda
make
./device_query
./matrix_mul 1024 5
./matrix_mul 2048 5
```

### 2. Run the Automated Benchmark & Test Suites
```bash
./benchmarks/run_benchmarks.sh
./tests/test_cuda.sh
./tests/test_hardening.sh
```

### 3. Build the Minimal / Optimized Bootable ISO
```bash
sudo ./build/build_iso.sh
# Or build the 44.42%-reduced optimized ISO from candidate rootfs:
sudo ./build/build_optimized_iso.sh --from-candidate
```

### 4. Test Boot in QEMU (BIOS & UEFI)
```bash
./tests/test_boot.sh --optimized --uefi
python3 tests/verify_iso_uefi_bios.py /mnt/d/cuda-lite-linux-optimized.iso
```

---

## License
* **CUDA-Lite Scripts, Build Recipes & Benchmarks**: MIT License (see [LICENSE](LICENSE)).
* **Base System & Linux Kernel**: GPLv2 / GPLv3 / LGPLv2.1+.
* **NVIDIA Drivers, CUDA Toolkit & cuDNN**: NVIDIA Software License Agreement, CUDA Toolkit EULA & cuDNN SLA.
