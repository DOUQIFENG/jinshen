# 编地形：网页用的 wasm 和离线工具用的 .so
gcc -O3 -march=x86-64-v2 -ffp-contract=off -shared -fPIC -o build/land.so tools/land.c -lm && clang --target=wasm32 -O3 -ffp-contract=off -nostdlib -fvisibility=hidden -Wl,--no-entry -Wl,--export-dynamic -Wl,-z,stack-size=65536 -o web/assets/land.wasm tools/land.c && ls -la web/assets/land.wasm build/land.so | awk '{print $5,$9}'
