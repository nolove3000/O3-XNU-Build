// Minimal Darwin ARM64 userspace console smoke test for XNU MockFS.
// The success line requires PID 1 and a working /dev/console.
.text
.globl _start
_start:
 mov x16,#20
 svc #0x80
 b.cs idle
 cmp x0,#1
 b.ne idle
 adrp x0,console@PAGE
 add x0,x0,console@PAGEOFF
 mov x1,#1
 mov x2,#0
 mov x16,#5
 svc #0x80
 b.cs idle
 mov x19,x0
 adrp x1,message@PAGE
 add x1,x1,message@PAGEOFF
 mov x2,#32
 mov x16,#4
 svc #0x80
idle:
 mov x0,#0
 mov x1,#0
 mov x2,#0
 mov x3,#0
 mov x4,#0
 mov x16,#93
 svc #0x80
 b idle
.section __TEXT,__cstring,cstring_literals
console: .asciz "/dev/console"
message: .ascii "O3-DARWIN-USER PID=1 CONSOLE OK\n"
line_end: .byte 0
.data
.align 3
.quad 0
