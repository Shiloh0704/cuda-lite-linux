#!/bin/bash
set -e
cat << 'EOF' > /tmp/test_nvcc.cu
#include <stdio.h>
#include <cuda_runtime.h>

__global__ void dummy_kernel() {}

int main() {
    printf("NVCC Host/Device compilation test: SUCCESS\n");
    return 0;
}
EOF

nvcc -O2 /tmp/test_nvcc.cu -o /tmp/test_nvcc
/tmp/test_nvcc
rm -f /tmp/test_nvcc.cu /tmp/test_nvcc
echo "NVCC verification: PASSED"
