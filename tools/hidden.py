#!/usr/bin/env python3
"""Runs a program on a desktop of its own (Windows only): real windows and real rendering, but nothing the user can see
and no way to take the focus from a game or a text.

    python tools/hidden.py SECONDS program arguments ...

Prints what the program has printed and ends with its exit code. After SECONDS the program is stopped (code 124).
"""
import ctypes, os, subprocess, sys, tempfile
from ctypes import wintypes as w

ALL_ACCESS, WRITE, SHARED, CREATE = 0x10000000, 0x40000000, 3, 2
USE_HANDLES, NO_CONSOLE = 0x100, 0x08000000
# somebody may be playing another game: its controller would press buttons in here too
NO_CONTROLLER = ["SDL_XINPUT_ENABLED", "SDL_JOYSTICK_RAWINPUT", "SDL_JOYSTICK_WGI", "SDL_JOYSTICK_GAMEINPUT", "SDL_JOYSTICK_DIRECTINPUT", "SDL_DIRECTINPUT_ENABLED", "SDL_JOYSTICK_HIDAPI"]
user, kernel = ctypes.WinDLL("user32", use_last_error=True), ctypes.WinDLL("kernel32", use_last_error=True)


class StartupInfo(ctypes.Structure):
    _fields_ = [("size", w.DWORD), ("reserved", w.LPWSTR), ("desktop", w.LPWSTR), ("title", w.LPWSTR), ("x", w.DWORD), ("y", w.DWORD), ("width", w.DWORD), ("height", w.DWORD), ("columns", w.DWORD), ("rows", w.DWORD),
        ("fill", w.DWORD), ("flags", w.DWORD), ("show", w.WORD), ("reserved_size", w.WORD), ("reserved_data", ctypes.c_void_p), ("input", w.HANDLE), ("output", w.HANDLE), ("error", w.HANDLE)]


class ProcessInfo(ctypes.Structure):
    _fields_ = [("process", w.HANDLE), ("thread", w.HANDLE), ("process_id", w.DWORD), ("thread_id", w.DWORD)]


class Security(ctypes.Structure):
    _fields_ = [("size", w.DWORD), ("descriptor", ctypes.c_void_p), ("inherit", w.BOOL)]


user.CreateDesktopW.restype = w.HANDLE; user.CreateDesktopW.argtypes = [w.LPCWSTR, w.LPCWSTR, ctypes.c_void_p, w.DWORD, w.DWORD, ctypes.c_void_p]; user.CloseDesktop.argtypes = [w.HANDLE]
kernel.CreateFileW.restype = w.HANDLE; kernel.CreateFileW.argtypes = [w.LPCWSTR, w.DWORD, w.DWORD, ctypes.c_void_p, w.DWORD, w.DWORD, w.HANDLE]
kernel.WaitForSingleObject.argtypes = [w.HANDLE, w.DWORD]; kernel.TerminateProcess.argtypes = [w.HANDLE, w.UINT]; kernel.GetExitCodeProcess.argtypes = [w.HANDLE, ctypes.POINTER(w.DWORD)]; kernel.CloseHandle.argtypes = [w.HANDLE]


def run(seconds, command):
    os.environ.update(dict.fromkeys(NO_CONTROLLER, "0"))
    name = f"swarm_{os.getpid()}"; desktop = user.CreateDesktopW(name, None, None, 0, ALL_ACCESS, None)
    if not desktop: raise ctypes.WinError(ctypes.get_last_error())
    handle, log = tempfile.mkstemp(suffix=".log"); os.close(handle); inherit = Security(ctypes.sizeof(Security), None, True); file = kernel.CreateFileW(log, WRITE, SHARED, ctypes.byref(inherit), CREATE, 0, None)
    start = StartupInfo(size=ctypes.sizeof(StartupInfo), desktop="WinSta0\\" + name, flags=USE_HANDLES, output=file, error=file); info = ProcessInfo()
    program = command[0] if os.path.isabs(command[0]) else subprocess.check_output(["where", command[0]], text=True).split("\n")[0].strip()
    line = ctypes.create_unicode_buffer(subprocess.list2cmdline([os.path.realpath(program)] + command[1:]))  # the real file: a starter script would lose the output
    if not kernel.CreateProcessW(None, line, None, None, True, NO_CONSOLE, None, None, ctypes.byref(start), ctypes.byref(info)): raise ctypes.WinError(ctypes.get_last_error())
    late = kernel.WaitForSingleObject(info.process, int(seconds * 1000)) != 0
    if late: kernel.TerminateProcess(info.process, 124)
    code = w.DWORD(); kernel.WaitForSingleObject(info.process, 5000); kernel.GetExitCodeProcess(info.process, ctypes.byref(code))
    for handle in (file, info.process, info.thread): kernel.CloseHandle(handle)
    user.CloseDesktop(desktop)
    with open(log, encoding="utf-8", errors="replace") as f: print(f.read())
    os.remove(log); print(f"[exit {code.value}{f', stopped after {seconds:g} s' if late else ''}]"); return code.value


if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(run(float(sys.argv[1]), sys.argv[2:]))
