"""Build the source kernel only. No firmware acquisition or original kext prelink."""
from pathlib import Path
import tomllib
import os

def replace(path,old,new):
    p=Path(path)
    s=p.read_text()
    assert s.count(old)==1,old
    p.write_text(s.replace(old,new))

board=Path('device/board.toml')
s=board.read_text()
a=s.index('archives = [')
b=s.index(']',a)
s=s[:a]+'''archives = [
  "build-corecrypto-14.py",
  "build-corecrypto-14.py --namespace",
  "build-arm-driver.py ArmDTPlatform",
  "build-arm-driver.py ArmCpu",
  "build-libpthread-kernel.py",
  "build-mockfs-fixture.py",
'''+s[b:]
assert len(tomllib.loads(s)['kernel']['archives'])==6
board.write_text(s)
cfg=Path('device/configs/droidvm_defconfig')
keep='SOURCE_CORECRYPTO14 SOURCE_PTHREAD ARM_DT_PLATFORM ARMCPU DT_PANIC_REGION NATIVE_ARCH_TIMER NATIVE_PAN CRYPTO_BOOTSTRAP'.split()
lines=[l for l in cfg.read_text().splitlines() if l.split('=')[0] in {'CONFIG_XNU_'+key for key in keep}]
assert len(lines)==len(keep)
if os.environ.get("O3_PRELINK") == "true":
    lines.append("CONFIG_XNU_TRUST_CACHE_RUNTIME=y")
else:
    lines = ['CONFIG_XNU_CRYPTO_BOOTSTRAP="source"' if x.startswith('CONFIG_XNU_CRYPTO_BOOTSTRAP=') else x for x in lines]
lines.append('CONFIG_XNU_SOURCE_MOCKFS=y')
cfg.write_text('\n'.join(lines)+'\n')
replace('UniXNU/scripts/unixnu/cli.py','        kernel.build(ctx, modules)\n        kernel.prelink(ctx)','        kernel.build(ctx, modules)')
replace('UniXNU/scripts/build-xnu-4k-baseline.sh','-DXNU_NATIVE_PAN=$NATIVE_PAN','-DXNU_NATIVE_PAN=$NATIVE_PAN -DO3_AVF_UART=1')
# Only fetch dependencies of this source-link configuration. The unrelated
# NativeMetal gitlink is no longer available in its upstream repository.
replace('UniXNU/scripts/unixnu/feeds.py',
        "git(base, 'submodule', 'update', '--init', '--recursive')",
        "git(base, 'submodule', 'update', '--init', '--recursive', '--', 'drivers/ArmCpu', 'drivers/ArmDTPlatform', 'kits/NativePrelink') if base == ctx.root else git(base, 'submodule', 'update', '--init', '--recursive')")

# Xcode 16.4 on macOS 15 does not understand this Clang 17+ diagnostic.
import subprocess
probe = subprocess.run(['xcrun','--sdk','iphoneos','clang++','-x','c++','-fsyntax-only',
                        '-Werror=unknown-warning-option','-Wno-unnecessary-virtual-specifier','-'],
                       input=b'', capture_output=True)
if probe.returncode:
    if b'unknown warning option' not in probe.stderr:
        raise RuntimeError(probe.stderr.decode())
    replace('device/scripts/build-arm-driver.py', "'-Wno-unnecessary-virtual-specifier', ", "")
