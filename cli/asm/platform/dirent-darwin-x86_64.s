.text
.globl _lj_system_open_dir
_lj_system_open_dir:
    jmp _opendir$INODE64

.globl _lj_system_read_dir
_lj_system_read_dir:
    jmp _readdir$INODE64
