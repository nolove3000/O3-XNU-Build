# O3 XNU source build

Experimental ARM64 source-link checks for the XRing O3 AVF 16550 console.
Run the manual workflow on macOS 15 or 26. The job checks symbols in an unstripped
kernel. A short-lived encrypted artifact carries only the linked kernel. No system image is built.

The UART port follows the polled interface in
[UniXNU-droidvm](https://github.com/Droid-VM/UniXNU-droidvm/blob/283f251a9d14227f4e773e7b7396e81b1ee91df2/ipados27/patches/xnu-12377/droidvm-serial-uarts.patch)
with a separate device node and device bit for XNU 10063.141.1.
The build uses pinned Droid-VM/UniXNU and UniXNU-droidvm sources.
Upstream sources retain their respective licenses.
