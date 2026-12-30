# touches each page of a big stack frame, as Windows wants; the size is in rax
.globl __chkstk
__chkstk:
    push %rcx
    push %rax
    cmp $0x1000, %rax
    lea 24(%rsp), %rcx
    jb 2f
1:  sub $0x1000, %rcx
    orl $0, (%rcx)
    sub $0x1000, %rax
    cmp $0x1000, %rax
    ja 1b
2:  sub %rax, %rcx
    orl $0, (%rcx)
    pop %rax
    pop %rcx
    ret

.globl _setjmp
_setjmp:
    jmp *__imp___intrinsic_setjmp(%rip)
