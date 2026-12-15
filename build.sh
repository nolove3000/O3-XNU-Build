#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")" && pwd)
cd "${RUNNER_TEMP:?}"
git clone --filter=blob:none https://github.com/Droid-VM/UniXNU.git UniXNU
git -C UniXNU checkout baeb8f0cf2143bd84e6076252c7f90345cc6fef6
git clone --filter=blob:none https://github.com/Droid-VM/UniXNU-droidvm.git device
git -C device checkout bf7fc44cc3b1a92c842c84aa980993eaa74a2cd8
cp "$root/o3.patch" UniXNU/patches/xnu/o3-uart.patch
cp "$root/entry.patch" UniXNU/patches/xnu/o3-entry.patch
python3 "$root/prepare.py"
cd UniXNU
./unixnu defconfig droidvm_defconfig -D ../device
mkdir -p out/droidvm/tree/.cache/sources
cp "$RUNNER_TEMP"/headers/*.json out/droidvm/tree/.cache/sources/
./unixnu build kernel
kernel=out/droidvm/tree/build/xnu/ios-obj/DEVELOPMENT_ARM64_BCM2837/mach.development.bcm2837.unstripped.noctf
test -s "$kernel"
file "$kernel"
xcrun nm "$kernel" > "$RUNNER_TEMP/symbols"
grep -E '_o3_(init|put|tx_ready|fns)$' "$RUNNER_TEMP/symbols"
shasum -a 256 "$kernel"

# Encrypt only this source-linked kernel. Never upload the SDK, inputs or disk images.
"$(brew --prefix openssl@3)/bin/openssl" cms -encrypt -binary -aes-256-cbc -in "$kernel" -outform DER -out "$RUNNER_TEMP/kernel.cms" "$root/recipient.pem"
shasum -a 256 "$RUNNER_TEMP/kernel.cms"
