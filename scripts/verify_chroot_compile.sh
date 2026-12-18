#!/bin/bash
set -e
cat << 'EOF' > /tmp/test_compile.c
#include <stdio.h>
#include <cuda_runtime.h>
#include <cudnn.h>

int main() {
    printf("CUDA Runtime & cuDNN header include test: SUCCESS\n");
    printf("cuDNN Version: %d\n", CUDNN_VERSION);
    return 0;
}
EOF

gcc -I/usr/include/x86_64-linux-gnu /tmp/test_compile.c -lcudart -lcudnn -o /tmp/test_compile
/tmp/test_compile
rm -f /tmp/test_compile.c /tmp/test_compile
echo "Compilation and execution verification: PASSED"
