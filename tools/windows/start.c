/* What Microsoft's msvcrt.lib and vcruntime.lib would add, for linking on Linux without them.
   Everything else comes from Windows' own ucrtbase.dll and kernel32.dll. */
typedef unsigned long long u64;
typedef unsigned long u32;
int _fltused = 0;
u64 __security_cookie = 0x2B992DDFA232ull;
void __security_check_cookie(u64 c) { (void)c; }

/* thread-local storage */
u32 _tls_index = 0;
#pragma section(".tls", read, write)
#pragma section(".tls$ZZZ", read, write)
#pragma section(".CRT$XLA", read)
#pragma section(".CRT$XLZ", read)
#pragma section(".rdata$T", read)
__declspec(allocate(".tls")) char _tls_start = 0;
__declspec(allocate(".tls$ZZZ")) char _tls_end = 0;
__declspec(allocate(".CRT$XLA")) void *__xl_a = 0;
__declspec(allocate(".CRT$XLZ")) void *__xl_z = 0;
struct tls { u64 start, end, index, callbacks; u32 zero, flags; };
__declspec(allocate(".rdata$T")) const struct tls _tls_used = {
    (u64)&_tls_start, (u64)&_tls_end, (u64)&_tls_index, (u64)(&__xl_a + 1), 0, 0 };

#ifdef PROGRAM
int main(int, char **, char **);
int _configure_narrow_argv(int);
int _initialize_narrow_environment(void);
int *__p___argc(void);
char ***__p___argv(void);
char ***__p__environ(void);
int _set_app_type(int);
__declspec(noreturn) void exit(int);
void mainCRTStartup(void) {
    _set_app_type(1);
    _configure_narrow_argv(2);
    _initialize_narrow_environment();
    exit(main(*__p___argc(), *__p___argv(), *__p__environ()));
}
#else
int _DllMainCRTStartup(void *a, u32 b, void *c) { (void)a; (void)b; (void)c; return 1; }
#endif
