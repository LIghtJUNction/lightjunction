.text
.p2align 2

// Darwin arm64 passes each unnamed integer argument on the stack.
.globl _lj_posix_fcntl
_lj_posix_fcntl:
    stp x2, x30, [sp, #-16]!
    bl _fcntl
    ldp x2, x30, [sp], #16
    ret

.globl _lj_posix_openat
_lj_posix_openat:
    stp x3, x30, [sp, #-16]!
    bl _openat
    ldp x3, x30, [sp], #16
    ret
