/* One quick way from Python into the Blood library: `run(handle, text)`, about a quarter of what
   ctypes costs. It uses only Python's stable interface (3.10 and later), written out here so that
   it builds for every system without that system's Python. Older Pythons go through ctypes. */
#include <stddef.h>
void *malloc(size_t);
void free(void *);
#ifdef _WIN32
#define FROM_PYTHON __declspec(dllimport)
#define TO_PYTHON __declspec(dllexport)
#else
#define FROM_PYTHON
#define TO_PYTHON __attribute__((visibility("default")))
#endif
typedef struct _object PyObject;
typedef ptrdiff_t Py_ssize_t;
typedef unsigned long long u64;
typedef struct { const char *name; void *call; int flags; const char *doc; } PyMethodDef;
typedef struct { Py_ssize_t refs; void *type; void *init; Py_ssize_t index; void *copy; const char *name, *doc; Py_ssize_t size;
                 PyMethodDef *methods; void *slots, *traverse, *clear, *free; } PyModuleDef;
FROM_PYTHON extern PyObject *PyExc_RuntimeError;
FROM_PYTHON PyObject *PyModule_Create2(PyModuleDef *, int);
FROM_PYTHON unsigned long long PyLong_AsUnsignedLongLong(PyObject *);
FROM_PYTHON PyObject *PyUnicode_AsUTF8String(PyObject *);
FROM_PYTHON PyObject *PyUnicode_DecodeUTF8(const char *, Py_ssize_t, const char *);
FROM_PYTHON int PyBytes_AsStringAndSize(PyObject *, char **, Py_ssize_t *);
FROM_PYTHON void PyErr_SetString(PyObject *, const char *);
FROM_PYTHON PyObject *PyErr_NoMemory(void);
FROM_PYTHON PyObject *PyErr_Occurred(void);
FROM_PYTHON void *PyEval_SaveThread(void);
FROM_PYTHON void PyEval_RestoreThread(void *);
FROM_PYTHON void Py_DecRef(PyObject *);
FROM_PYTHON PyObject *PyBool_FromLong(long);

#define BUSY 0xFFFFFFFFFFFFFFFEull
#define BAD 0xFFFFFFFFFFFFFFFDull
#define ROOM 8192
static u64 (*tez_run)(u64, const char *, size_t, char *, size_t);

/* bind(address of tez_run) */
static PyObject *bind(PyObject *self, PyObject *const *args, Py_ssize_t n) {
    (void)self;
    tez_run = n == 1 ? (void *)(size_t)PyLong_AsUnsignedLongLong(args[0]) : 0;
    return PyBool_FromLong(tez_run != 0);
}

/* run(handle, text) */
static PyObject *run(PyObject *self, PyObject *const *args, Py_ssize_t n) {
    (void)self;
    if (n != 2 || !tez_run) { PyErr_SetString(PyExc_RuntimeError, "run(handle, text)"); return 0; }
    u64 handle = PyLong_AsUnsignedLongLong(args[0]);
    if (PyErr_Occurred()) return 0;
    PyObject *bytes = PyUnicode_AsUTF8String(args[1]);
    if (!bytes) return 0;
    char *text, small[ROOM], *out = small;
    Py_ssize_t len;
    PyBytes_AsStringAndSize(bytes, &text, &len);
    u64 room = ROOM, k;
    if (len > ROOM / 2) {
        room = (u64)len * 2;
        out = malloc(room);
    }
    while (out) {
        /* short texts keep Python's lock: letting go costs more than they take */
        void *state = len > 1 << 16 ? PyEval_SaveThread() : 0;
        k = tez_run(handle, text, (size_t)len, out, room);
        if (state) PyEval_RestoreThread(state);
        if (k <= room || k == BAD || k == ~0ull) break;
        if (k == BUSY) { /* another thread has it: let that one go on */
            PyEval_RestoreThread(PyEval_SaveThread());
            continue;
        }
        if (out != small) free(out);
        room = k;
        out = malloc(room);
    }
    Py_DecRef(bytes);
    if (!out) return PyErr_NoMemory();
    PyObject *answer = 0;
    if (k <= room) answer = PyUnicode_DecodeUTF8(out, (Py_ssize_t)k, 0);
    else PyErr_SetString(PyExc_RuntimeError, "tez_run failed");
    if (out != small) free(out);
    return answer;
}

#define FASTCALL 0x80
static PyMethodDef methods[] = {{"bind", bind, FASTCALL, 0}, {"run", run, FASTCALL, 0}, {0, 0, 0, 0}};
static PyModuleDef module = {1, 0, 0, 0, 0, "_call", 0, -1, methods, 0, 0, 0, 0};
TO_PYTHON PyObject *PyInit__call(void) { return PyModule_Create2(&module, 3); }
