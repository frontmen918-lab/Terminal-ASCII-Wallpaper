import ctypes
from ctypes import wintypes
import datetime
import math
import os
import random
import sys
import threading
import time
import traceback

try:
    import winsound
except Exception:
    winsound = None


class POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]


class RECT(ctypes.Structure):
    _fields_ = [
        ("left", ctypes.c_long),
        ("top", ctypes.c_long),
        ("right", ctypes.c_long),
        ("bottom", ctypes.c_long),
    ]


class FILETIME(ctypes.Structure):
    _fields_ = [
        ("dwLowDateTime", wintypes.DWORD),
        ("dwHighDateTime", wintypes.DWORD),
    ]


class MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [
        ("dwLength", wintypes.DWORD),
        ("dwMemoryLoad", wintypes.DWORD),
        ("ullTotalPhys", ctypes.c_uint64),
        ("ullAvailPhys", ctypes.c_uint64),
        ("ullTotalPageFile", ctypes.c_uint64),
        ("ullAvailPageFile", ctypes.c_uint64),
        ("ullTotalVirtual", ctypes.c_uint64),
        ("ullAvailVirtual", ctypes.c_uint64),
        ("ullAvailExtendedVirtual", ctypes.c_uint64),
    ]


class SYSTEM_POWER_STATUS(ctypes.Structure):
    _fields_ = [
        ("ACLineStatus", wintypes.BYTE),
        ("BatteryFlag", wintypes.BYTE),
        ("BatteryLifePercent", wintypes.BYTE),
        ("SystemStatusFlag", wintypes.BYTE),
        ("BatteryLifeTime", wintypes.DWORD),
        ("BatteryFullLifeTime", wintypes.DWORD),
    ]


class TEXTMETRICW(ctypes.Structure):
    _fields_ = [
        ("tmHeight", wintypes.LONG),
        ("tmAscent", wintypes.LONG),
        ("tmDescent", wintypes.LONG),
        ("tmInternalLeading", wintypes.LONG),
        ("tmExternalLeading", wintypes.LONG),
        ("tmAveCharWidth", wintypes.LONG),
        ("tmMaxCharWidth", wintypes.LONG),
        ("tmWeight", wintypes.LONG),
        ("tmOverhang", wintypes.LONG),
        ("tmDigitizedAspectX", wintypes.LONG),
        ("tmDigitizedAspectY", wintypes.LONG),
        ("tmFirstChar", wintypes.WCHAR),
        ("tmLastChar", wintypes.WCHAR),
        ("tmDefaultChar", wintypes.WCHAR),
        ("tmBreakChar", wintypes.WCHAR),
        ("tmItalic", wintypes.BYTE),
        ("tmUnderlined", wintypes.BYTE),
        ("tmStruckOut", wintypes.BYTE),
        ("tmPitchAndFamily", wintypes.BYTE),
        ("tmCharSet", wintypes.BYTE),
    ]


class PAINTSTRUCT(ctypes.Structure):
    _fields_ = [
        ("hdc", wintypes.HDC),
        ("fErase", wintypes.BOOL),
        ("rcPaint", RECT),
        ("fRestore", wintypes.BOOL),
        ("fIncUpdate", wintypes.BOOL),
        ("rgbReserved", wintypes.BYTE * 32),
    ]


WNDPROC = ctypes.WINFUNCTYPE(
    ctypes.c_ssize_t, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM
)


class WNDCLASSEXW(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.UINT),
        ("style", wintypes.UINT),
        ("lpfnWndProc", WNDPROC),
        ("cbClsExtra", ctypes.c_int),
        ("cbWndExtra", ctypes.c_int),
        ("hInstance", wintypes.HINSTANCE),
        ("hIcon", wintypes.HICON),
        ("hCursor", wintypes.HANDLE),
        ("hbrBackground", wintypes.HBRUSH),
        ("lpszMenuName", wintypes.LPCWSTR),
        ("lpszClassName", wintypes.LPCWSTR),
        ("hIconSm", wintypes.HICON),
    ]


user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
kernel32 = ctypes.windll.kernel32

# Per-Monitor V2 DPI Awareness
try:
    user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
except Exception:
    try:
        user32.SetProcessDPIAware()
    except Exception:
        pass

if ctypes.sizeof(ctypes.c_void_p) == 8:
    get_wnd_long = user32.GetWindowLongPtrW
    set_wnd_long = user32.SetWindowLongPtrW
    LONG_PTR = ctypes.c_longlong
else:
    get_wnd_long = user32.GetWindowLongW
    set_wnd_long = user32.SetWindowLongW
    LONG_PTR = ctypes.c_long

get_wnd_long.argtypes = [wintypes.HWND, ctypes.c_int]
get_wnd_long.restype = LONG_PTR
set_wnd_long.argtypes = [wintypes.HWND, ctypes.c_int, LONG_PTR]
set_wnd_long.restype = LONG_PTR

kernel32.GetConsoleWindow.restype = wintypes.HWND
kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
kernel32.GetModuleHandleW.restype = wintypes.HMODULE
kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
kernel32.OpenProcess.restype = wintypes.HANDLE
kernel32.TerminateProcess.argtypes = [wintypes.HANDLE, wintypes.UINT]
kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
kernel32.GetSystemTimes.argtypes = [
    ctypes.POINTER(FILETIME),
    ctypes.POINTER(FILETIME),
    ctypes.POINTER(FILETIME),
]
kernel32.GetSystemTimes.restype = wintypes.BOOL
kernel32.GlobalMemoryStatusEx.argtypes = [ctypes.POINTER(MEMORYSTATUSEX)]
kernel32.GlobalMemoryStatusEx.restype = wintypes.BOOL
kernel32.GetSystemPowerStatus.argtypes = [ctypes.POINTER(SYSTEM_POWER_STATUS)]
kernel32.GetSystemPowerStatus.restype = wintypes.BOOL
kernel32.GetDiskFreeSpaceExW.argtypes = [
    wintypes.LPCWSTR,
    ctypes.POINTER(ctypes.c_uint64),
    ctypes.POINTER(ctypes.c_uint64),
    ctypes.POINTER(ctypes.c_uint64),
]
kernel32.GetDiskFreeSpaceExW.restype = wintypes.BOOL
kernel32.GetTickCount64.argtypes = []
kernel32.GetTickCount64.restype = ctypes.c_uint64

user32.RegisterClassExW.argtypes = [ctypes.POINTER(WNDCLASSEXW)]
user32.RegisterClassExW.restype = wintypes.ATOM
user32.CreateWindowExW.argtypes = [
    wintypes.DWORD,
    wintypes.LPCWSTR,
    wintypes.LPCWSTR,
    wintypes.DWORD,
    ctypes.c_int,
    ctypes.c_int,
    ctypes.c_int,
    ctypes.c_int,
    wintypes.HWND,
    wintypes.HMENU,
    wintypes.HINSTANCE,
    wintypes.LPVOID,
]
user32.CreateWindowExW.restype = wintypes.HWND
user32.DefWindowProcW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
user32.DefWindowProcW.restype = ctypes.c_ssize_t
user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
user32.SetForegroundWindow.argtypes = [wintypes.HWND]
user32.SetForegroundWindow.restype = wintypes.BOOL
user32.BringWindowToTop.argtypes = [wintypes.HWND]
user32.BringWindowToTop.restype = wintypes.BOOL
user32.InvalidateRect.argtypes = [wintypes.HWND, ctypes.POINTER(RECT), wintypes.BOOL]
user32.InvalidateRect.restype = wintypes.BOOL
user32.BeginPaint.argtypes = [wintypes.HWND, ctypes.POINTER(PAINTSTRUCT)]
user32.BeginPaint.restype = wintypes.HDC
user32.EndPaint.argtypes = [wintypes.HWND, ctypes.POINTER(PAINTSTRUCT)]
user32.EndPaint.restype = wintypes.BOOL
user32.DrawTextW.argtypes = [
    wintypes.HDC,
    wintypes.LPCWSTR,
    ctypes.c_int,
    ctypes.POINTER(RECT),
    wintypes.UINT,
]
user32.DrawTextW.restype = ctypes.c_int
user32.LoadCursorW.argtypes = [wintypes.HINSTANCE, ctypes.c_void_p]
user32.LoadCursorW.restype = wintypes.HANDLE
user32.SetCursor.argtypes = [wintypes.HANDLE]
user32.SetCursor.restype = wintypes.HANDLE
user32.GetAsyncKeyState.argtypes = [ctypes.c_int]
user32.GetAsyncKeyState.restype = wintypes.SHORT
user32.PeekMessageW.argtypes = [
    ctypes.POINTER(wintypes.MSG),
    wintypes.HWND,
    wintypes.UINT,
    wintypes.UINT,
    wintypes.UINT,
]
user32.PeekMessageW.restype = wintypes.BOOL
user32.TranslateMessage.argtypes = [ctypes.POINTER(wintypes.MSG)]
user32.DispatchMessageW.argtypes = [ctypes.POINTER(wintypes.MSG)]
user32.DispatchMessageW.restype = ctypes.c_ssize_t
user32.PostQuitMessage.argtypes = [ctypes.c_int]
user32.GetDC.argtypes = [wintypes.HWND]
user32.GetDC.restype = wintypes.HDC
user32.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
user32.FillRect.argtypes = [wintypes.HDC, ctypes.POINTER(RECT), wintypes.HBRUSH]
user32.MessageBoxW.argtypes = [wintypes.HWND, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.UINT]
user32.IsWindowVisible.argtypes = [wintypes.HWND]
user32.IsWindowVisible.restype = wintypes.BOOL
user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(RECT)]
user32.GetWindowRect.restype = wintypes.BOOL
user32.GetClientRect.argtypes = [wintypes.HWND, ctypes.POINTER(RECT)]
user32.GetClientRect.restype = wintypes.BOOL
user32.ScreenToClient.argtypes = [wintypes.HWND, ctypes.POINTER(POINT)]
user32.ScreenToClient.restype = wintypes.BOOL
user32.SetParent.argtypes = [wintypes.HWND, wintypes.HWND]
user32.SetParent.restype = wintypes.HWND
user32.GetParent.argtypes = [wintypes.HWND]
user32.GetParent.restype = wintypes.HWND
user32.SetWindowPos.argtypes = [
    wintypes.HWND,
    wintypes.HWND,
    ctypes.c_int,
    ctypes.c_int,
    ctypes.c_int,
    ctypes.c_int,
    ctypes.c_uint,
]

gdi32.CreateCompatibleDC.argtypes = [wintypes.HDC]
gdi32.CreateCompatibleDC.restype = wintypes.HDC
gdi32.CreateCompatibleBitmap.argtypes = [wintypes.HDC, ctypes.c_int, ctypes.c_int]
gdi32.CreateCompatibleBitmap.restype = wintypes.HBITMAP
gdi32.SelectObject.argtypes = [wintypes.HDC, wintypes.HGDIOBJ]
gdi32.SelectObject.restype = wintypes.HGDIOBJ
gdi32.DeleteObject.argtypes = [wintypes.HGDIOBJ]
gdi32.DeleteDC.argtypes = [wintypes.HDC]
gdi32.BitBlt.argtypes = [
    wintypes.HDC,
    ctypes.c_int,
    ctypes.c_int,
    ctypes.c_int,
    ctypes.c_int,
    wintypes.HDC,
    ctypes.c_int,
    ctypes.c_int,
    wintypes.DWORD,
]
gdi32.CreateSolidBrush.argtypes = [wintypes.COLORREF]
gdi32.CreateSolidBrush.restype = wintypes.HBRUSH
gdi32.CreatePen.argtypes = [ctypes.c_int, ctypes.c_int, wintypes.COLORREF]
gdi32.CreatePen.restype = wintypes.HPEN
gdi32.RoundRect.argtypes = [
    wintypes.HDC,
    ctypes.c_int,
    ctypes.c_int,
    ctypes.c_int,
    ctypes.c_int,
    ctypes.c_int,
    ctypes.c_int,
]
gdi32.RoundRect.restype = wintypes.BOOL
gdi32.Polygon.argtypes = [wintypes.HDC, ctypes.POINTER(POINT), ctypes.c_int]
gdi32.Polygon.restype = wintypes.BOOL
gdi32.SetBkMode.argtypes = [wintypes.HDC, ctypes.c_int]
gdi32.SetTextColor.argtypes = [wintypes.HDC, wintypes.COLORREF]
gdi32.TextOutW.argtypes = [wintypes.HDC, ctypes.c_int, ctypes.c_int, wintypes.LPCWSTR, ctypes.c_int]
gdi32.GetTextMetricsW.argtypes = [wintypes.HDC, ctypes.POINTER(TEXTMETRICW)]
gdi32.CreateFontW.argtypes = [
    ctypes.c_int,
    ctypes.c_int,
    ctypes.c_int,
    ctypes.c_int,
    ctypes.c_int,
    wintypes.DWORD,
    wintypes.DWORD,
    wintypes.DWORD,
    wintypes.DWORD,
    wintypes.DWORD,
    wintypes.DWORD,
    wintypes.DWORD,
    wintypes.DWORD,
    wintypes.LPCWSTR,
]
gdi32.CreateFontW.restype = wintypes.HFONT

GWL_STYLE = -16
WS_CHILD = 0x40000000
WS_POPUP = 0x80000000
WS_VISIBLE = 0x10000000
WS_CLIPSIBLINGS = 0x04000000
WS_CAPTION = 0x00C00000
WS_SYSMENU = 0x00080000
WS_MINIMIZEBOX = 0x00020000
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_NOACTIVATE = 0x08000000
WS_EX_TOPMOST = 0x00000008

HWND_BOTTOM = wintypes.HWND(1)
HWND_TOPMOST = wintypes.HWND(-1)
SWP_NOSIZE = 0x0001
SWP_NOMOVE = 0x0002
SWP_NOZORDER = 0x0004
SWP_NOACTIVATE = 0x0010
SWP_FRAMECHANGED = 0x0020
SWP_SHOWWINDOW = 0x0040
SW_HIDE = 0
SW_SHOWNORMAL = 1
SW_SHOWNOACTIVATE = 4

PM_REMOVE = 0x0001
WM_DESTROY = 0x0002
WM_PAINT = 0x000F
WM_CLOSE = 0x0010
WM_QUIT = 0x0012
WM_ERASEBKGND = 0x0014
WM_MOUSEMOVE = 0x0200
WM_LBUTTONDOWN = 0x0201
SRCCOPY = 0x00CC0020
TRANSPARENT = 1
PS_SOLID = 0

DT_LEFT = 0x0000
DT_CENTER = 0x0001
DT_VCENTER = 0x0004
DT_SINGLELINE = 0x0020

VK_ESCAPE = 0x1B
VK_CONTROL = 0x11
VK_MENU = 0x12
VK_SPACE = 0x20
VK_F1 = 0x70

QP_KEYS = [
    ("Q", ord("Q")),
    ("W", ord("W")),
    ("E", ord("E")),
    ("R", ord("R")),
    ("T", ord("T")),
    ("Y", ord("Y")),
    ("U", ord("U")),
    ("I", ord("I")),
    ("O", ord("O")),
    ("P", ord("P")),
]

IDC_ARROW = ctypes.c_void_p(32512)
IDC_HAND = ctypes.c_void_p(32649)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PID_FILE = os.path.join(BASE_DIR, "wallpaper.pid")
GHOST_PID_FILE = os.path.join(BASE_DIR, "ghost.pid")
ERR_FILE = os.path.join(BASE_DIR, "error.log")

ASCII_RAMP = " .'`^\",:;Il!i><~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"
RAMP_LEN = len(ASCII_RAMP) - 1
BH_RAMP = " .,:;-~=+*#%@$"
BH_RAMP_LEN = len(BH_RAMP) - 1

FAKE_FILES = [
    "[DEL] C:\\Windows\\System32\\drivers\\acpi.sys",
    "[DEL] C:\\Users\\Admin\\Desktop\\passwords.txt",
    "[INJ] C:\\ProgramData\\svchost_hook.dll -> OK",
    "[DMP] C:\\Users\\Admin\\Chrome\\Login Data",
    "[DEL] C:\\Windows\\System32\\config\\SAM.bak",
    "[EXF] C:\\Users\\Admin\\Documents\\keys.zip",
    "[INJ] C:\\Windows\\Temp\\rat_kernel_v4.sys",
    "[DEL] C:\\Users\\Admin\\Desktop\\tokens.json",
    "[DEL] C:\\Windows\\System32\\winload.efi",
    "[EXF] C:\\Users\\Admin\\Discord\\Local Storage",
]

SPY_TICKER_LINES = [
    "> [CAM] frame_0941.jpg -> UPLOADED",
    "> [MIC] ambient_voice: RECORDING...",
    "> [KEY] hook_win32_kbd -> ATTACHED",
    "> [NET] C2 185.220.101.44:4444 [OK]",
    "> [SYS] shadow_copy_wipe -> DONE",
    "> [EYE] target_gaze_lock -> ACTIVE",
    "> [MEM] reading_discord_tokens...",
]

FAKE_KEYLOG_LINES = [
    "[14:01] [WIN] Alt+Tab -> Desktop",
    "[14:01] [KEY] pass: ********918",
    "[14:02] [CLIP] steam_guard_code_7X4K",
    "[14:02] [KEY] кто здесь? [ENTER]",
    "[14:02] [TOKEN] discord_mfa_eyJhbG...",
    "[14:03] [CAM] blink_detected (0.14s)",
    "[14:03] [KEY] выключи это [BACKSPACE]",
    "[14:04] [EXFIL] sending 42.8 MB -> OK",
]

CRISP_FONT = {
    "А": [" ## ", "#  #", "####", "#  #", "#  #"],
    "Б": ["####", "#   ", "### ", "#  #", "### "],
    "В": ["### ", "#  #", "### ", "#  #", "### "],
    "Д": ["  ## ", " #  #", " #  #", "#####", "#   #"],
    "Е": ["####", "#   ", "### ", "#   ", "####"],
    "Ж": ["# # #", " ### ", "  #  ", " ### ", "# # #"],
    "З": ["### ", "   #", " ## ", "   #", "### "],
    "И": ["#  #", "# ##", "## #", "#  #", "#  #"],
    "Л": ["  ##", " # #", " # #", "#  #", "#  #"],
    "Н": ["#  #", "#  #", "####", "#  #", "#  #"],
    "О": [" ## ", "#  #", "#  #", "#  #", " ## "],
    "Р": ["### ", "#  #", "### ", "#   ", "#   "],
    "С": [" ###", "#   ", "#   ", "#   ", " ###"],
    "Т": ["#####", "  #  ", "  #  ", "  #  ", "  #  "],
    "У": ["#  #", "#  #", " ###", "   #", "### "],
    "Ш": ["# # #", "# # #", "# # #", "# # #", "#####"],
    "Ь": ["#   ", "#   ", "### ", "#  #", "### "],
    "Я": [" ###", "#  #", " ###", "  ##", "#  #"],
    "!": [" # ", " # ", " # ", "   ", " # "],
    " ": ["  ", "  ", "  ", "  ", "  "],
}

BIG_CLOCK_DIGITS = {
    "0": ["█████", "█   █", "█   █", "█   █", "█████"],
    "1": ["  ██ ", " ███ ", "  ██ ", "  ██ ", "█████"],
    "2": ["█████", "    █", "█████", "█    ", "█████"],
    "3": ["█████", "    █", " ████", "    █", "█████"],
    "4": ["█   █", "█   █", "█████", "    █", "    █"],
    "5": ["█████", "█    ", "█████", "    █", "█████"],
    "6": ["█████", "█    ", "█████", "█   █", "█████"],
    "7": ["█████", "    █", "   █ ", "  █  ", "  █  "],
    "8": ["█████", "█   █", "█████", "█   █", "█████"],
    "9": ["█████", "█   █", "█████", "    █", "█████"],
    ":": ["   ", " █ ", "   ", " █ ", "   "],
    " ": ["   ", "   ", "   ", "   ", "   "],
}

RU_WEEKDAYS = ("ПН", "ВТ", "СР", "ЧТ", "ПТ", "СБ", "ВС")
RU_MONTHS = (
    "", "ЯНВ", "ФЕВ", "МАР", "АПР", "МАЙ", "ИЮН",
    "ИЮЛ", "АВГ", "СЕН", "ОКТ", "НОЯ", "ДЕК",
)
SPARK_BLOCKS = " ▁▂▃▄▅▆▇█"

MINI_BONE_ART = [
    "       .:;+#%@",
    " .--. :+*##%@M",
    "( .. )===###BM",
    " '..'====###BM",
    "( .. )===###BM",
    " '--' :+*##%@M",
]

SKULL_ART = [
    "      .ed\"\"\"\" \"\"\"$$$$be.      ",
    "    -\"           ^\"\"**$$$e.   ",
    "  .\"                   '$$$c  ",
    " /     [@@@@]     [@@@@] $$$  ",
    "|      [@@@@]     [@@@@]  $$$ ",
    "|            .::.         $$$ ",
    " \\          :$$$$:       .$$/ ",
    "  '.         \"\"\"\"       .$$'  ",
    "    '\\  || || || || || /'     ",
    "      \\ || || || || ||/       ",
    "       '--------------'       ",
]

WEBCAM_SILHOUETTE = [
    "          .---.          ",
    "        .'     '.        ",
    "       /  o   o  \\       ",
    "      |     ^     |      ",
    "       \\  '---'  /       ",
    "     .--'-------'--.     ",
    "   .'               '.   ",
    "  /    [OBSERVING]    \\  ",
]

UFO_ART = [
    "     .-\"\"\"-.     ",
    "   .'  ===  '.   ",
    "  / _o_o_o_o_ \\  ",
    " '-------------' ",
]

BLOOD_STREAMS = [
    (-0.76, 0.74, 1.1, 0.4),
    (-0.52, 1.06, 1.4, 1.7),
    (-0.26, 0.86, 1.2, 2.9),
    (0.02, 1.12, 1.3, 4.1),
    (0.28, 1.08, 1.4, 0.9),
    (0.56, 0.94, 1.2, 2.3),
]

# Звуковые паттерны (частота Гц, длительность мс)
SFX_ON = [(520, 45), (780, 60)]
SFX_OFF = [(680, 45), (420, 60)]
SFX_STEP = [(740, 45), (960, 50)]
SFX_ALARM = [(960, 65), (620, 65), (960, 85)]
SFX_BSOD = [(210, 170), (130, 240)]
SFX_SKULL = [(185, 80), (145, 80), (105, 160)]
SFX_CLEAN = [(523, 55), (659, 55), (784, 70), (1046, 110)]
SFX_QUASAR = [(290, 50), (460, 50), (680, 55), (980, 85)]
SFX_QUAKE = [(105, 85), (85, 85), (115, 85), (78, 110)]
SFX_UFO = [(610, 55), (840, 55), (610, 55), (920, 75)]
SFX_PAUSE = [(620, 60), (480, 90)]

APP_STATE = {
    "mode": "rat",          # "rat" или "clean"
    "rat_sim_t": 0.0,
    "av_hwnd": None,
    "av_phase": "detected", # "detected", "cleaning", "done", "already_clean"
    "av_clean_start": 0.0,
    "av_done_at": 0.0,
    "av_progress": 0,
    "av_btn_hover": False,
    "av_btn_rect": (160, 290, 400, 336),
    # Пасхалки F3–F12
    "webcam_until": 0.0,    # F3
    "rage_mode": False,     # F4
    "bsod_until": 0.0,      # F5
    "bsod_start": 0.0,
    "skull_until": 0.0,     # F6
    "matrix_mode": False,   # F7
    "keylog_until": 0.0,    # F8
    "quasar_until": 0.0,    # F9
    "apple_offset": 0.0,    # F10
    "blood_moon": False,    # F11
    "show_help": False,     # F12
    # Пасхалки Q–P
    "sound_on": True,       # Q
    "meteor_storm": False,  # W
    "quake_until": 0.0,     # E
    "rgb_mode": False,      # R
    "gmatrix_until": 0.0,   # T
    "golden_tree": False,   # Y
    "ufo_start": 0.0,       # U
    "ufo_until": 0.0,
    "invert_mode": False,   # I
    "hypno_bh": False,      # O
    "paused": False,        # P
}

_SOUND_LOCK = threading.Lock()


def play_sfx(pattern, force=False):
    """Асинхронные системные звуки winsound без блокировки рендера."""
    if winsound is None or (not APP_STATE["sound_on"] and not force):
        return

    def _worker():
        if not _SOUND_LOCK.acquire(blocking=False):
            return
        try:
            for freq, dur in pattern:
                if freq <= 0:
                    time.sleep(dur / 1000.0)
                else:
                    winsound.Beep(max(37, min(32767, int(freq))), max(10, int(dur)))
        except Exception:
            pass
        finally:
            _SOUND_LOCK.release()

    threading.Thread(target=_worker, daemon=True).start()


def rgb_color(r, g, b):
    return (r & 0xFF) | ((g & 0xFF) << 8) | ((b & 0xFF) << 16)


def lerp_rgb(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return (
        max(0, min(255, int(c1[0] + (c2[0] - c1[0]) * t))),
        max(0, min(255, int(c1[1] + (c2[1] - c1[1]) * t))),
        max(0, min(255, int(c1[2] + (c2[2] - c1[2]) * t))),
    )


def scale_rgb(c, f):
    f = max(0.0, min(1.0, f))
    return (
        max(0, min(255, int(c[0] * f))),
        max(0, min(255, int(c[1] * f))),
        max(0, min(255, int(c[2] * f))),
    )


def is_key_down(vk):
    return (user32.GetAsyncKeyState(vk) & 0x8000) != 0


def hide_console_if_present():
    try:
        con = kernel32.GetConsoleWindow()
        if con:
            user32.ShowWindow(con, SW_HIDE)
    except Exception:
        pass


def terminate_pid_file(pid_path):
    try:
        if os.path.exists(pid_path):
            with open(pid_path, "r", encoding="utf-8") as f:
                old_pid = int(f.read().strip())
            if old_pid != os.getpid():
                h_proc = kernel32.OpenProcess(1, False, old_pid)
                if h_proc:
                    kernel32.TerminateProcess(h_proc, 0)
                    kernel32.CloseHandle(h_proc)
                    time.sleep(0.10)
    except Exception:
        pass


def kill_previous_instance():
    terminate_pid_file(PID_FILE)
    terminate_pid_file(GHOST_PID_FILE)
    try:
        with open(PID_FILE, "w", encoding="utf-8") as f:
            f.write(str(os.getpid()))
    except Exception:
        pass


def get_cursor_pos():
    pt = POINT()
    user32.GetCursorPos(ctypes.byref(pt))
    return pt.x, pt.y


def build_crisp_mask(word, gap=1):
    base_rows = [""] * 5
    sep = " " * gap
    for idx, ch in enumerate(word.upper()):
        glyph = CRISP_FONT.get(ch, CRISP_FONT[" "])
        for r in range(5):
            base_rows[r] += glyph[r] + (sep if idx < len(word) - 1 else "")
    return base_rows


def draw_readable_glitch_banner(
    ch_buf, rgb_buf, cols, rows, lines_words, cx, cy, max_x, max_y, is_in_bh_fn, elapsed, rage=False
):
    masks = [build_crisp_mask(w, gap=1) for w in lines_words]
    max_w = max((len(m[0]) for m in masks if m), default=0)
    total_h = len(masks) * 5 + max(0, len(masks) - 1) * 1

    if max_w + 4 > max_x - 2 or total_h + 4 > max_y - 2:
        banner_txt = "  " + " ".join(lines_words) + "  "
        bw = min(max_x - 2, max(len(banner_txt) + 4, 22))
        bh = 5
        bx = max(1, min(max_x - bw - 1, int(cx - bw // 2)))
        by = max(2, min(max_y - bh - 1, int(cy - bh // 2)))
        for dy in range(bh):
            yy = by + dy
            for dx in range(bw):
                xx = bx + dx
                if 0 <= yy < max_y and 0 <= xx < max_x and not is_in_bh_fn(xx, yy):
                    if dy in (0, bh - 1):
                        ch_buf[yy][xx] = "═"
                        rgb_buf[yy][xx] = (255, 32, 42)
                    elif dx in (0, bw - 1):
                        ch_buf[yy][xx] = "║"
                        rgb_buf[yy][xx] = (255, 32, 42)
                    else:
                        ch_buf[yy][xx] = " "
                        rgb_buf[yy][xx] = (0, 0, 0)
        tx = bx + max(2, (bw - len(banner_txt)) // 2)
        ty = by + 2
        for i, ch in enumerate(banner_txt[: bw - 4]):
            xx = tx + i
            if 0 <= ty < max_y and 0 <= xx < max_x and not is_in_bh_fn(xx, ty):
                ch_buf[ty][xx] = ch
                rgb_buf[ty][xx] = (255, 245, 245)
        return

    pad_x = 2
    pad_y = 1
    plate_w = max_w + pad_x * 2
    plate_h = total_h + pad_y * 2
    px0 = max(1, min(max_x - plate_w - 1, int(cx - plate_w // 2)))
    py0 = max(2, min(max_y - plate_h - 1, int(cy - plate_h // 2)))

    blink_frame = (int(elapsed * (12 if rage else 6)) % 2) == 0
    border_c = (255, 36, 46) if blink_frame else (175, 14, 22)

    for dy in range(plate_h):
        yy = py0 + dy
        if not (0 <= yy < max_y and yy < rows):
            continue
        for dx in range(plate_w):
            xx = px0 + dx
            if not (0 <= xx < max_x and xx < cols) or is_in_bh_fn(xx, yy):
                continue
            if dy == 0:
                ch_buf[yy][xx] = "╔" if dx == 0 else ("╗" if dx == plate_w - 1 else "═")
                rgb_buf[yy][xx] = border_c
            elif dy == plate_h - 1:
                ch_buf[yy][xx] = "╚" if dx == 0 else ("╝" if dx == plate_w - 1 else "═")
                rgb_buf[yy][xx] = border_c
            elif dx == 0 or dx == plate_w - 1:
                ch_buf[yy][xx] = "║"
                rgb_buf[yy][xx] = border_c
            else:
                ch_buf[yy][xx] = " "
                rgb_buf[yy][xx] = (0, 0, 0)

    cur_y = py0 + pad_y
    for mask in masks:
        mw = len(mask[0])
        sx0 = px0 + (plate_w - mw) // 2
        for r_i, mrow in enumerate(mask):
            yy = cur_y + r_i
            if not (0 <= yy < max_y and yy < rows):
                continue
            row_jit = random.choice((-1, 0, 1)) if (random.random() < (0.28 if rage else 0.10)) else 0
            for c_i, ch in enumerate(mrow):
                if ch == "#":
                    sx = sx0 + c_i + row_jit + 1
                    if px0 + 1 <= sx < px0 + plate_w - 1 and not is_in_bh_fn(sx, yy):
                        ch_buf[yy][sx] = "▓"
                        rgb_buf[yy][sx] = (230, 18, 28)
            for c_i, ch in enumerate(mrow):
                if ch == "#":
                    xx = sx0 + c_i + row_jit
                    if px0 + 1 <= xx < px0 + plate_w - 1 and not is_in_bh_fn(xx, yy):
                        ch_buf[yy][xx] = "█"
                        rgb_buf[yy][xx] = (255, 242, 244) if not (rage and random.random() < 0.18) else (255, 65, 72)
        cur_y += 6


def wnd_proc(hwnd, msg, wparam, lparam):
    if msg == WM_ERASEBKGND:
        return 1
    if msg == WM_DESTROY:
        user32.PostQuitMessage(0)
        return 0
    return user32.DefWindowProcW(hwnd, msg, wparam, lparam)


WND_PROC_CB = WNDPROC(wnd_proc)


def paint_antivirus_window(hwnd):
    ps = PAINTSTRUCT()
    hdc = user32.BeginPaint(hwnd, ctypes.byref(ps))
    rc = RECT()
    user32.GetClientRect(hwnd, ctypes.byref(rc))
    w = max(1, rc.right - rc.left)
    h = max(1, rc.bottom - rc.top)

    mem_dc = gdi32.CreateCompatibleDC(hdc)
    mem_bmp = gdi32.CreateCompatibleBitmap(hdc, w, h)
    old_bmp = gdi32.SelectObject(mem_dc, mem_bmp)
    gdi32.SetBkMode(mem_dc, TRANSPARENT)

    phase = APP_STATE["av_phase"]
    progress = APP_STATE["av_progress"]
    hover = APP_STATE["av_btn_hover"]

    bg_brush = gdi32.CreateSolidBrush(rgb_color(246, 249, 252))
    user32.FillRect(mem_dc, ctypes.byref(rc), bg_brush)
    gdi32.DeleteObject(bg_brush)

    if phase == "detected":
        hdr_col = rgb_color(208, 48, 44)
        sub_txt = "Обнаружены критические угрозы (3) — требуется очистка"
    elif phase == "cleaning":
        hdr_col = rgb_color(18, 162, 86)
        sub_txt = f"Удаление RAT и восстановление системы... {progress}%"
    else:
        hdr_col = rgb_color(16, 158, 82)
        sub_txt = "Угрозы удалены! Ваша система полностью защищена"

    hdr_rc = RECT(0, 0, w, 96)
    hdr_brush = gdi32.CreateSolidBrush(hdr_col)
    user32.FillRect(mem_dc, ctypes.byref(hdr_rc), hdr_brush)
    gdi32.DeleteObject(hdr_brush)

    shield_pts2 = (POINT * 6)(
        POINT(48, 18),
        POINT(74, 27),
        POINT(70, 59),
        POINT(48, 76),
        POINT(26, 59),
        POINT(22, 27),
    )
    sh_brush = gdi32.CreateSolidBrush(rgb_color(255, 255, 255))
    sh_pen = gdi32.CreatePen(PS_SOLID, 2, rgb_color(230, 245, 235))
    old_br = gdi32.SelectObject(mem_dc, sh_brush)
    old_pn = gdi32.SelectObject(mem_dc, sh_pen)
    gdi32.Polygon(mem_dc, shield_pts2, 6)
    gdi32.SelectObject(mem_dc, old_br)
    gdi32.SelectObject(mem_dc, old_pn)
    gdi32.DeleteObject(sh_brush)
    gdi32.DeleteObject(sh_pen)

    f_shield = gdi32.CreateFontW(-17, 0, 0, 0, 700, 0, 0, 0, 1, 0, 0, 5, 0, "Segoe UI")
    f_title = gdi32.CreateFontW(-24, 0, 0, 0, 700, 0, 0, 0, 1, 0, 0, 5, 0, "Segoe UI")
    f_sub = gdi32.CreateFontW(-15, 0, 0, 0, 400, 0, 0, 0, 1, 0, 0, 5, 0, "Segoe UI")
    f_item = gdi32.CreateFontW(-15, 0, 0, 0, 600, 0, 0, 0, 1, 0, 0, 5, 0, "Consolas")
    f_btn = gdi32.CreateFontW(-17, 0, 0, 0, 700, 0, 0, 0, 1, 0, 0, 5, 0, "Segoe UI")

    old_font = gdi32.SelectObject(mem_dc, f_shield)
    gdi32.SetTextColor(mem_dc, hdr_col)
    r_sh = RECT(22, 26, 74, 68)
    user32.DrawTextW(mem_dc, "360", -1, ctypes.byref(r_sh), DT_CENTER | DT_VCENTER | DT_SINGLELINE)

    gdi32.SelectObject(mem_dc, f_title)
    gdi32.SetTextColor(mem_dc, rgb_color(255, 255, 255))
    r_title = RECT(92, 18, w - 16, 52)
    user32.DrawTextW(mem_dc, "360 Total Security", -1, ctypes.byref(r_title), DT_LEFT | DT_VCENTER | DT_SINGLELINE)

    gdi32.SelectObject(mem_dc, f_sub)
    gdi32.SetTextColor(mem_dc, rgb_color(238, 248, 242))
    r_sub = RECT(92, 54, w - 16, 82)
    user32.DrawTextW(mem_dc, sub_txt, -1, ctypes.byref(r_sub), DT_LEFT | DT_VCENTER | DT_SINGLELINE)

    card_rc = RECT(24, 114, w - 24, 246)
    card_br = gdi32.CreateSolidBrush(rgb_color(255, 255, 255))
    card_pen = gdi32.CreatePen(PS_SOLID, 1, rgb_color(218, 226, 234))
    old_br = gdi32.SelectObject(mem_dc, card_br)
    old_pn = gdi32.SelectObject(mem_dc, card_pen)
    gdi32.RoundRect(mem_dc, card_rc.left, card_rc.top, card_rc.right, card_rc.bottom, 10, 10)
    gdi32.SelectObject(mem_dc, old_br)
    gdi32.SelectObject(mem_dc, old_pn)
    gdi32.DeleteObject(card_br)
    gdi32.DeleteObject(card_pen)

    threats = [
        ("Trojan.Win32.RAT.EyeMonitor", 35),
        ("Ransom.Win32.FileEncryptor", 70),
        ("Rootkit.Desktop.OverlayHook", 95),
    ]

    if phase == "already_clean":
        gdi32.SelectObject(mem_dc, f_sub)
        gdi32.SetTextColor(mem_dc, rgb_color(22, 138, 72))
        r_ok = RECT(38, 145, w - 38, 215)
        user32.DrawTextW(
            mem_dc,
            "Вирусов и RAT-модулей не найдено. Защита активна.",
            -1,
            ctypes.byref(r_ok),
            DT_CENTER | DT_VCENTER | DT_SINGLELINE,
        )
    else:
        for idx, (t_name, clear_at) in enumerate(threats):
            y_row = 128 + idx * 36
            gdi32.SelectObject(mem_dc, f_item)
            gdi32.SetTextColor(mem_dc, rgb_color(40, 48, 58))
            r_name = RECT(40, y_row, w - 165, y_row + 28)
            user32.DrawTextW(mem_dc, t_name, -1, ctypes.byref(r_name), DT_LEFT | DT_VCENTER | DT_SINGLELINE)

            cleaned = (phase == "done") or (phase == "cleaning" and progress >= clear_at)
            gdi32.SelectObject(mem_dc, f_sub)
            if cleaned:
                gdi32.SetTextColor(mem_dc, rgb_color(18, 152, 78))
                st_txt = "[ УДАЛЁН ]"
            else:
                gdi32.SetTextColor(mem_dc, rgb_color(212, 42, 42))
                st_txt = "[ ОПАСНО ]"
            r_st = RECT(w - 155, y_row, w - 36, y_row + 28)
            user32.DrawTextW(mem_dc, st_txt, -1, ctypes.byref(r_st), DT_CENTER | DT_VCENTER | DT_SINGLELINE)

    bar_l, bar_t, bar_r, bar_b = 24, 260, w - 24, 274
    bar_bg = gdi32.CreateSolidBrush(rgb_color(224, 232, 238))
    bar_bg_rc = RECT(bar_l, bar_t, bar_r, bar_b)
    user32.FillRect(mem_dc, ctypes.byref(bar_bg_rc), bar_bg)
    gdi32.DeleteObject(bar_bg)

    if phase in ("cleaning", "done", "already_clean"):
        pct = 100 if phase in ("done", "already_clean") else progress
        fill_r = bar_l + int((bar_r - bar_l) * (pct / 100.0))
        if fill_r > bar_l:
            bar_fg = gdi32.CreateSolidBrush(rgb_color(22, 178, 92))
            bar_fg_rc = RECT(bar_l, bar_t, fill_r, bar_b)
            user32.FillRect(mem_dc, ctypes.byref(bar_fg_rc), bar_fg)
            gdi32.DeleteObject(bar_fg)

    bx1, by1, bx2, by2 = (w - 250) // 2, 290, (w + 250) // 2, 338
    APP_STATE["av_btn_rect"] = (bx1, by1, bx2, by2)

    if phase == "detected":
        btn_col = rgb_color(16, 152, 76) if hover else rgb_color(22, 178, 90)
        btn_txt = "Очистить вирусы"
    elif phase == "cleaning":
        btn_col = rgb_color(120, 155, 136)
        btn_txt = f"Очистка... {progress}%"
    else:
        btn_col = rgb_color(20, 130, 185) if hover else rgb_color(26, 152, 212)
        btn_txt = "Готово (Закрыть)"

    btn_br = gdi32.CreateSolidBrush(btn_col)
    btn_pen = gdi32.CreatePen(PS_SOLID, 1, btn_col)
    old_br = gdi32.SelectObject(mem_dc, btn_br)
    old_pn = gdi32.SelectObject(mem_dc, btn_pen)
    gdi32.RoundRect(mem_dc, bx1, by1, bx2, by2, 12, 12)
    gdi32.SelectObject(mem_dc, old_br)
    gdi32.SelectObject(mem_dc, old_pn)
    gdi32.DeleteObject(btn_br)
    gdi32.DeleteObject(btn_pen)

    gdi32.SelectObject(mem_dc, f_btn)
    gdi32.SetTextColor(mem_dc, rgb_color(255, 255, 255))
    r_btn = RECT(bx1, by1, bx2, by2)
    user32.DrawTextW(mem_dc, btn_txt, -1, ctypes.byref(r_btn), DT_CENTER | DT_VCENTER | DT_SINGLELINE)

    gdi32.SelectObject(mem_dc, old_font)
    gdi32.DeleteObject(f_shield)
    gdi32.DeleteObject(f_title)
    gdi32.DeleteObject(f_sub)
    gdi32.DeleteObject(f_item)
    gdi32.DeleteObject(f_btn)

    gdi32.BitBlt(hdc, 0, 0, w, h, mem_dc, 0, 0, SRCCOPY)

    gdi32.SelectObject(mem_dc, old_bmp)
    gdi32.DeleteObject(mem_bmp)
    gdi32.DeleteDC(mem_dc)
    user32.EndPaint(hwnd, ctypes.byref(ps))


def av_wnd_proc(hwnd, msg, wparam, lparam):
    if msg == WM_ERASEBKGND:
        return 1
    if msg == WM_PAINT:
        paint_antivirus_window(hwnd)
        return 0
    if msg == WM_CLOSE:
        user32.ShowWindow(hwnd, SW_HIDE)
        return 0
    if msg == WM_MOUSEMOVE:
        mx = ctypes.c_short(lparam & 0xFFFF).value
        my = ctypes.c_short((lparam >> 16) & 0xFFFF).value
        x1, y1, x2, y2 = APP_STATE["av_btn_rect"]
        in_btn = (x1 <= mx <= x2) and (y1 <= my <= y2)
        if in_btn != APP_STATE["av_btn_hover"]:
            APP_STATE["av_btn_hover"] = in_btn
            user32.InvalidateRect(hwnd, None, False)
        user32.SetCursor(user32.LoadCursorW(None, IDC_HAND if in_btn else IDC_ARROW))
        return 0
    if msg == WM_LBUTTONDOWN:
        mx = ctypes.c_short(lparam & 0xFFFF).value
        my = ctypes.c_short((lparam >> 16) & 0xFFFF).value
        x1, y1, x2, y2 = APP_STATE["av_btn_rect"]
        if (x1 <= mx <= x2) and (y1 <= my <= y2):
            if APP_STATE["av_phase"] == "detected":
                APP_STATE["av_phase"] = "cleaning"
                APP_STATE["av_clean_start"] = time.time()
                APP_STATE["av_progress"] = 0
                play_sfx(SFX_ON)
                user32.InvalidateRect(hwnd, None, False)
            elif APP_STATE["av_phase"] in ("done", "already_clean"):
                user32.ShowWindow(hwnd, SW_HIDE)
        return 0
    return user32.DefWindowProcW(hwnd, msg, wparam, lparam)


AV_WND_PROC_CB = WNDPROC(av_wnd_proc)


def create_antivirus_window(sw, sh):
    h_inst = kernel32.GetModuleHandleW(None)
    cls_name = "Fake360TotalSecurityClass"

    wc = WNDCLASSEXW()
    wc.cbSize = ctypes.sizeof(WNDCLASSEXW)
    wc.style = 0
    wc.lpfnWndProc = AV_WND_PROC_CB
    wc.hInstance = h_inst
    wc.hCursor = user32.LoadCursorW(None, IDC_ARROW)
    wc.lpszClassName = cls_name
    user32.RegisterClassExW(ctypes.byref(wc))

    win_w, win_h = 560, 395
    pos_x = max(0, (sw - win_w) // 2)
    pos_y = max(0, (sh - win_h) // 2)

    hwnd = user32.CreateWindowExW(
        WS_EX_TOPMOST,
        cls_name,
        "360 Total Security — Антивирус",
        WS_CAPTION | WS_SYSMENU | WS_MINIMIZEBOX,
        pos_x,
        pos_y,
        win_w,
        win_h,
        None,
        None,
        h_inst,
        None,
    )
    return hwnd


def open_antivirus_window():
    av_hwnd = APP_STATE["av_hwnd"]
    if not av_hwnd:
        return
    if APP_STATE["mode"] == "rat":
        APP_STATE["av_phase"] = "detected"
        APP_STATE["av_progress"] = 0
    else:
        APP_STATE["av_phase"] = "already_clean"
        APP_STATE["av_progress"] = 100
    APP_STATE["av_btn_hover"] = False
    user32.ShowWindow(av_hwnd, SW_SHOWNORMAL)
    user32.SetWindowPos(
        av_hwnd, HWND_TOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_SHOWWINDOW
    )
    user32.BringWindowToTop(av_hwnd)
    user32.SetForegroundWindow(av_hwnd)
    user32.InvalidateRect(av_hwnd, None, False)


def create_wallpaper_window(sw, sh):
    h_inst = kernel32.GetModuleHandleW(None)
    cls_name = "SlimeCakeAsciiWallpaperClass"

    wc = WNDCLASSEXW()
    wc.cbSize = ctypes.sizeof(WNDCLASSEXW)
    wc.style = 0
    wc.lpfnWndProc = WND_PROC_CB
    wc.hInstance = h_inst
    wc.lpszClassName = cls_name
    user32.RegisterClassExW(ctypes.byref(wc))

    hwnd = user32.CreateWindowExW(
        WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE,
        cls_name,
        "TerminalLiveWallpaper",
        WS_POPUP | WS_VISIBLE | WS_CLIPSIBLINGS,
        0,
        0,
        sw,
        sh,
        None,
        None,
        h_inst,
        None,
    )
    if not hwnd:
        raise RuntimeError("Не удалось создать окно обоев.")

    parent_hwnd, insert_after = None, None
    attached = False
    if parent_hwnd:
        user32.SetParent(hwnd, parent_hwnd)
        if user32.GetParent(hwnd) == parent_hwnd:
            attached = True
            set_wnd_long(hwnd, GWL_STYLE, WS_CHILD | WS_VISIBLE | WS_CLIPSIBLINGS)
            pt = POINT(0, 0)
            user32.ScreenToClient(parent_hwnd, ctypes.byref(pt))

            if insert_after:
                z_after = insert_after
                flags = SWP_NOACTIVATE | SWP_FRAMECHANGED | SWP_SHOWWINDOW
            else:
                z_after = 0
                flags = SWP_NOZORDER | SWP_NOACTIVATE | SWP_FRAMECHANGED | SWP_SHOWWINDOW

            user32.SetWindowPos(hwnd, z_after, pt.x, pt.y, sw, sh, flags)

            r = RECT()
            if user32.GetWindowRect(hwnd, ctypes.byref(r)) and (r.left != 0 or r.top != 0):
                user32.SetWindowPos(hwnd, z_after, pt.x - r.left, pt.y - r.top, sw, sh, flags)

    if not attached:
        set_wnd_long(hwnd, GWL_STYLE, WS_POPUP | WS_VISIBLE)
        user32.SetWindowPos(
            hwnd,
            HWND_BOTTOM,
            0,
            0,
            sw,
            sh,
            SWP_NOACTIVATE | SWP_FRAMECHANGED | SWP_SHOWWINDOW,
        )

    user32.ShowWindow(hwnd, SW_SHOWNOACTIVATE)
    return hwnd, attached, insert_after


# ==============================================================================
# ЦЕНТРАЛЬНАЯ ЗОНА: TON 618 + ЗВЁЗДЫ + F9 КВАЗАР + O ГИПНОЗ-СПИРАЛЬ
# ==============================================================================
def precompute_ton618(cols, rows, aspect, bh_cx, bh_cy, zone_rx, zone_ry):
    r_bh = min(zone_rx * 0.24, (zone_ry * aspect) * 0.43)
    r_bh = max(4.8, r_bh)

    tilt = -0.17
    cos_t = math.cos(tilt)
    sin_t = math.sin(tilt)

    disk_r_in = r_bh * 1.10
    disk_r_out = r_bh * 4.10
    halo_r_in = r_bh * 1.00
    halo_r_out = r_bh * 2.15

    cells = []
    zone_mask = [[False] * cols for _ in range(rows)]

    y_min = max(0, int(bh_cy - zone_ry) - 1)
    y_max = min(rows - 1, int(bh_cy + zone_ry) + 1)
    x_min = max(0, int(bh_cx - zone_rx) - 1)
    x_max = min(cols - 1, int(bh_cx + zone_rx) + 1)

    for y in range(y_min, y_max + 1):
        ny = (y - bh_cy) / zone_ry
        ny2 = ny * ny
        for x in range(x_min, x_max + 1):
            nx = (x - bh_cx) / zone_rx
            edge_d2 = nx * nx + ny2
            if edge_d2 > 1.0:
                continue

            zone_mask[y][x] = True

            px = x - bh_cx
            py = (y - bh_cy) * aspect
            r = math.hypot(px, py)
            ang = math.atan2(py, px)

            rx = px * cos_t - py * sin_t
            ry = px * sin_t + py * cos_t
            disk_r = math.hypot(rx, ry * 2.75)
            disk_ang = math.atan2(ry * 2.75, rx)

            edge_fade = max(0.0, min(1.0, (1.0 - edge_d2) / 0.16))
            in_core = r < r_bh
            photon = math.exp(-((r - r_bh * 1.05) / (r_bh * 0.14)) ** 2)

            halo_band = 0.0
            if halo_r_in <= r <= halo_r_out:
                ht = (r - halo_r_in) / (halo_r_out - halo_r_in)
                vert_bias = 0.45 + 0.55 * abs(math.sin(ang - tilt))
                halo_band = (math.sin(ht * math.pi) ** 0.75) * vert_bias

            disk_band = 0.0
            is_front_disk = ry >= r_bh * 0.12
            if disk_r_in <= disk_r <= disk_r_out:
                dt = (disk_r - disk_r_in) / (disk_r_out - disk_r_in)
                radial_env = ((1.0 - dt) ** 1.12) * min(1.0, dt / 0.12)
                ring_grooves = 0.72 + 0.28 * math.sin(disk_r * 2.05)
                disk_band = radial_env * ring_grooves

            doppler = 0.80 + 0.32 * (-rx / max(1.0, disk_r))

            if in_core or photon > 0.04 or halo_band > 0.04 or disk_band > 0.04:
                cells.append((
                    x, y, r, ang, disk_r, disk_ang,
                    in_core, is_front_disk,
                    photon * edge_fade,
                    halo_band * edge_fade,
                    disk_band * edge_fade,
                    doppler,
                ))

    rng = random.Random(618)
    stars = []
    star_chars = (".", ".", "'", "`", "+", "*")
    star_colors = (
        (255, 250, 225),
        (255, 232, 165),
        (225, 238, 255),
        (255, 245, 200),
        (205, 218, 240),
    )
    attempts = 0
    while len(stars) < 105 and attempts < 1600:
        attempts += 1
        sx = rng.randint(x_min, x_max)
        sy = rng.randint(y_min, y_max)
        if not zone_mask[sy][sx]:
            continue
        px = sx - bh_cx
        py = (sy - bh_cy) * aspect
        r = math.hypot(px, py)
        if r < r_bh * 1.22:
            continue
        stars.append((
            sx,
            sy,
            rng.choice(star_chars),
            rng.choice(star_colors),
            rng.uniform(0.0, math.tau),
            rng.uniform(1.4, 4.2),
            rng.uniform(0.45, 1.0),
        ))

    vortex_particles = []
    for _ in range(36):
        vortex_particles.append([
            rng.uniform(0.0, math.tau),
            rng.uniform(r_bh * 1.6, zone_rx * 0.92),
            rng.uniform(0.20, 0.45),
            rng.choice(("*", "+", ".", "~")),
        ])

    return {
        "cx": bh_cx,
        "cy": bh_cy,
        "aspect": aspect,
        "zone_rx": zone_rx,
        "r_bh": r_bh,
        "cells": cells,
        "stars": stars,
        "zone_mask": zone_mask,
        "vortex": vortex_particles,
    }


def render_ton618_zone(ch_buf, rgb_buf, bh_data, elapsed, cursor_boost, quasar_active, hypno_active=False):
    rows = len(ch_buf)
    cols = len(ch_buf[0]) if rows else 0

    for sx, sy, s_ch, base_rgb, ph, spd, base_b in bh_data["stars"]:
        twinkle = 0.50 + 0.50 * math.sin(elapsed * (spd * (2.2 if quasar_active else 1.0)) + ph)
        br = min(1.0, base_b * (0.45 + 0.55 * twinkle) * (1.25 if quasar_active else (1.0 + 0.15 * cursor_boost)))
        if br > 0.25:
            ch_buf[sy][sx] = "*" if (quasar_active or (s_ch == "+" and twinkle > 0.88)) else s_ch
            if hypno_active:
                col_s = (225, 130, 255)
            elif quasar_active:
                col_s = lerp_rgb(base_rgb, (165, 232, 255), 0.55)
            else:
                col_s = base_rgb
            rgb_buf[sy][sx] = (
                int(col_s[0] * br),
                int(col_s[1] * br),
                int(col_s[2] * br),
            )

    speed_mult = 2.6 if quasar_active else (2.1 if hypno_active else 1.0)
    spin_fast = elapsed * (2.6 + 0.9 * cursor_boost) * speed_mult
    spin_halo = elapsed * (1.7 + 0.5 * cursor_boost) * speed_mult

    for (
        x, y, r, ang, disk_r, disk_ang,
        in_core, is_front_disk,
        photon, halo_band, disk_band, doppler
    ) in bh_data["cells"]:
        if hypno_active:
            # O: Фиолетово-циановая гипнотическая спираль
            spiral = 0.5 + 0.5 * math.sin(ang * 4.0 + r * 0.85 - elapsed * 6.8)
            lum = spiral * max(0.30, disk_band * 1.15, halo_band * 1.05, photon * 1.25)
            if in_core and r < bh_data["r_bh"] * 0.45:
                ch_buf[y][x] = "@"
                rgb_buf[y][x] = (255, 240, 255) if (int(elapsed * 8) % 2 == 0) else (165, 65, 255)
                continue
            if lum < 0.10:
                continue
            lum_c = min(1.0, lum)
            ch_buf[y][x] = BH_RAMP[max(1, min(BH_RAMP_LEN, int(lum_c * BH_RAMP_LEN)))]
            mix = 0.5 + 0.5 * math.sin(r * 0.45 - elapsed * 4.0)
            rgb_buf[y][x] = lerp_rgb(
                scale_rgb((245, 55, 235), lum_c),
                scale_rgb((45, 238, 255), lum_c),
                mix,
            )
            continue

        front_disk_val = 0.0
        if disk_band > 0.0 and (not in_core or is_front_disk):
            omega = (2.8 * speed_mult) / (0.65 + disk_r * 0.085)
            swirl1 = 0.55 + 0.45 * math.sin(disk_ang * 3.0 - elapsed * omega * 1.45 + disk_r * 0.52)
            swirl2 = 0.65 + 0.35 * math.cos(disk_ang * 5.0 - spin_fast - disk_r * 0.33)
            front_disk_val = disk_band * (0.42 + 0.58 * swirl1 * swirl2) * doppler

        if in_core:
            if is_front_disk and front_disk_val > 0.22:
                lum = min(1.0, front_disk_val * (1.35 if quasar_active else 1.15))
            else:
                ch_buf[y][x] = " "
                rgb_buf[y][x] = (0, 0, 0)
                continue
        else:
            halo_val = 0.0
            if halo_band > 0.0:
                h_swirl = 0.55 + 0.45 * math.sin(ang * 4.0 - spin_halo + r * 0.42)
                halo_val = halo_band * (0.45 + 0.55 * h_swirl) * (0.85 + 0.20 * math.cos(ang))

            photon_pulse = photon * (0.92 + 0.14 * math.sin(ang * 6.0 - spin_fast * 1.3))
            lum = max(front_disk_val * 1.12, halo_val * 0.94, photon_pulse * (1.55 if quasar_active else 1.28))

        if lum < 0.09:
            continue

        lum_c = min(1.0, lum * (1.18 if quasar_active else 1.0))
        ch_idx = max(1, min(BH_RAMP_LEN, int(lum_c * BH_RAMP_LEN)))
        ch_buf[y][x] = BH_RAMP[ch_idx]

        if quasar_active:
            if lum_c > 0.72:
                t = (lum_c - 0.72) / 0.28
                rc, gc, bc = int(195 + 60 * t), int(238 + 17 * t), 255
            elif lum_c > 0.36:
                t = (lum_c - 0.36) / 0.36
                rc, gc, bc = int(75 + 165 * t), int(185 + 55 * t), int(255 - 40 * (1.0 - t))
            else:
                t = lum_c / 0.36
                rc, gc, bc = int(40 + 80 * t), int(95 + 90 * t), int(155 + 100 * t)
        else:
            if lum_c > 0.78:
                t = (lum_c - 0.78) / 0.22
                rc = 255
                gc = int(228 + 27 * t)
                bc = int(95 + 145 * t)
            elif lum_c > 0.40:
                t = (lum_c - 0.40) / 0.38
                rc = int(235 + 20 * t)
                gc = int(160 + 68 * t)
                bc = int(16 + 79 * t)
            else:
                t = lum_c / 0.40
                rc = int(95 + 140 * t)
                gc = int(52 + 108 * t)
                bc = int(4 + 12 * t)

        rgb_buf[y][x] = (rc, gc, bc)

    if quasar_active or hypno_active:
        bcx, bcy = bh_data["cx"], bh_data["cy"]
        asp = bh_data["aspect"]
        rbh = bh_data["r_bh"]
        zrx = bh_data["zone_rx"]
        for vp in bh_data["vortex"]:
            if not APP_STATE["paused"]:
                vp[0] += 0.24
                vp[1] -= vp[2] * 1.4
                if vp[1] <= rbh * 1.05:
                    vp[1] = random.uniform(zrx * 0.70, zrx * 1.15)
                    vp[0] = random.uniform(0.0, math.tau)
            px = int(round(bcx + math.cos(vp[0]) * vp[1]))
            py = int(round(bcy + (math.sin(vp[0]) * vp[1]) / asp))
            if 0 <= px < cols and 0 <= py < rows:
                ch_buf[py][px] = vp[3]
                if hypno_active:
                    rgb_buf[py][px] = (245, 95, 255) if (vp[1] < rbh * 2.4) else (75, 235, 255)
                else:
                    rgb_buf[py][px] = (145, 232, 255) if (vp[1] < rbh * 2.4) else (255, 215, 95)


# ==============================================================================
# ВЕРХНЯЯ ЗОНА: КРУПНАЯ ЯБЛОНЯ + F10 МАШИНА ВРЕМЕНИ + Y ЗОЛОТОЙ УРОЖАЙ
# ==============================================================================
def get_tree_cx_for_gen(gen, x1, x2):
    mid = (x1 + x2) // 2
    span = max(4, min(11, (x2 - x1) // 5))
    pattern = (0, span, -span + 1, span - 2, -span, 3)
    return max(x1 + 13, min(x2 - 13, mid + pattern[gen % len(pattern)]))


def build_apple_tree(gen, x1, x2, ground_y):
    rng = random.Random(2026 + gen * 9187)
    cx = get_tree_cx_for_gen(gen, x1, x2)
    next_cx = get_tree_cx_for_gen(gen + 1, x1, x2)

    zone_w = max(30, x2 - x1)
    avail_h = max(10, ground_y)

    trunk_h = max(4, min(7, int(avail_h * 0.42)))
    canopy_rx = max(10.0, min(16.0, zone_w * 0.24))
    canopy_ry = max(3.6, min(5.4, avail_h * 0.36))
    canopy_cy = max(canopy_ry + 0.8, ground_y - trunk_h - canopy_ry * 0.35)

    trunk_map = {}
    branch_map = {}

    def put_trunk(px, py, ch, gs):
        if x1 <= px < x2 and 0 <= py <= ground_y:
            trunk_map[(px, py)] = (ch, gs)

    def put_branch(px, py, ch, gs):
        if x1 <= px < x2 and 0 <= py <= ground_y and (px, py) not in trunk_map:
            branch_map[(px, py)] = (ch, gs)

    put_trunk(cx - 3, ground_y, "/", 0.06)
    put_trunk(cx - 2, ground_y, "/", 0.04)
    put_trunk(cx - 1, ground_y, "|", 0.02)
    put_trunk(cx, ground_y, "#", 0.00)
    put_trunk(cx + 1, ground_y, "|", 0.02)
    put_trunk(cx + 2, ground_y, "\\", 0.04)
    put_trunk(cx + 3, ground_y, "\\", 0.06)

    for step in range(1, trunk_h + 1):
        yy = ground_y - step
        gf = step / float(trunk_h + 1)
        put_trunk(cx - 1, yy, "|" if step > 1 else "(", gf)
        put_trunk(cx, yy, "#" if step < trunk_h else "|", gf)
        put_trunk(cx + 1, yy, "|" if step > 1 else ")", gf)

    fork_y = ground_y - trunk_h
    put_trunk(cx - 1, fork_y, "\\", 0.72)
    put_trunk(cx, fork_y, "Y", 0.72)
    put_trunk(cx + 1, fork_y, "/", 0.72)

    branch_specs = [
        (-1, -1, 4, "\\"),
        (1, -1, 4, "/"),
        (-2, -1, 3, "_"),
        (2, -1, 3, "_"),
        (0, -1, 3, "|"),
        (-2, 0, 3, "_"),
        (2, 0, 3, "_"),
    ]
    for dx_s, dy_s, length, bch in branch_specs:
        bx, by = cx, fork_y
        for s in range(1, length + 1):
            bx += dx_s if (s == 1 or abs(dx_s) == 1) else (1 if dx_s > 0 else -1)
            if dy_s != 0 and (s % 2 == 1 or abs(dx_s) <= 1):
                by += dy_s
            put_branch(bx, by, bch if s < length else ("/" if dx_s > 0 else "\\"), 0.68 + 0.08 * s)

    snow_caps = []
    all_wood = set(trunk_map.keys()) | set(branch_map.keys())
    for wx, wy in branch_map.keys():
        if wy - 1 >= 1 and (wx, wy - 1) not in all_wood:
            snow_caps.append((wx, wy - 1, rng.choice(("~", "_", "*", "="))))
    for dx_c in (-1, 0, 1):
        if (cx + dx_c, fork_y - 1) not in all_wood:
            snow_caps.append((cx + dx_c, fork_y - 1, "~"))

    lobes = [
        (cx, canopy_cy, canopy_rx, canopy_ry),
        (cx - canopy_rx * 0.48, canopy_cy + 0.8, canopy_rx * 0.64, canopy_ry * 0.80),
        (cx + canopy_rx * 0.48, canopy_cy + 0.7, canopy_rx * 0.64, canopy_ry * 0.80),
        (cx + rng.uniform(-2.0, 2.0), canopy_cy - canopy_ry * 0.35, canopy_rx * 0.68, canopy_ry * 0.75),
    ]
    leaf_chars = ("@", "#", "&", "%", "8", "Q", "*")
    leaves = []
    y_lo = max(1, int(canopy_cy - canopy_ry - 2))
    y_hi = min(ground_y - 2, int(canopy_cy + canopy_ry + 2))
    x_lo = max(x1 + 1, int(cx - canopy_rx - 2))
    x_hi = min(x2 - 2, int(cx + canopy_rx + 2))

    for yy in range(y_lo, y_hi + 1):
        for xx in range(x_lo, x_hi + 1):
            best_d = 9.0
            for lx, ly, lrx, lry in lobes:
                d = ((xx - lx) / lrx) ** 2 + ((yy - ly) / lry) ** 2
                if d < best_d:
                    best_d = d
            if best_d <= 1.00 + rng.uniform(-0.10, 0.12):
                ch = rng.choice(leaf_chars[:4]) if best_d < 0.72 else rng.choice(leaf_chars[2:])
                grow_order = max(0.0, min(1.0, best_d * 0.76 + rng.uniform(0.0, 0.24)))
                fall_order = max(0.02, min(0.98, rng.uniform(0.05, 0.95)))
                tint = rng.random()
                leaves.append((xx, yy, ch, grow_order, fall_order, tint))

    apple_candidates = [
        (lx, ly) for (lx, ly, _, go, _, _) in leaves
        if go < 0.82 and ly >= y_lo + 1 and ly <= ground_y - 3
    ]
    rng.shuffle(apple_candidates)
    apples = []
    for ax, ay in apple_candidates:
        if all(abs(ax - ox) + abs(ay - oy) * 2 >= 5 for ox, oy in apples):
            apples.append((ax, ay))
        if len(apples) >= 9:
            break
    if not apples and leaves:
        apples.append((leaves[0][0], leaves[0][1]))

    hero_apple = min(apples, key=lambda p: (abs(p[0] - next_cx), -p[1])) if apples else (cx, max(2, ground_y - 4))
    other_apples = [a for a in apples if a != hero_apple]

    return {
        "gen": gen,
        "cx": cx,
        "next_cx": next_cx,
        "ground_y": ground_y,
        "trunk": [(x, y, ch, gs) for (x, y), (ch, gs) in trunk_map.items()],
        "branches": [(x, y, ch, gs) for (x, y), (ch, gs) in branch_map.items()],
        "snow_caps": snow_caps,
        "leaves": leaves,
        "other_apples": other_apples,
        "hero_apple": hero_apple,
    }


class AppleTreeZone:
    CYCLE_LEN = 40.0
    PHASE_STAMPS = (0.0, 7.2, 14.8, 21.8, 29.6, 34.6)

    def __init__(self, x1, x2, split_mid_y, bh_mask, bh_cy, bh_zone_ry, rows):
        self.x1 = x1
        self.x2 = x2
        self.split_mid_y = split_mid_y
        self.bh_mask = bh_mask
        self.rows = rows

        bh_top = max(11, int(bh_cy - bh_zone_ry))
        self.ground_y = max(9, bh_top - 2)
        self.soil_max_y = min(split_mid_y, bh_top + 6)

        self.gen = 0
        self.curr_tree = build_apple_tree(0, x1, x2, self.ground_y)
        self.next_tree = build_apple_tree(1, x1, x2, self.ground_y)

        self.falling_leaves = []
        self.dropped_leaf_ids = set()
        self.fallen_ground_leaves = {}
        self.snowflakes = []
        self.gold_sparks = []

    def skip_to_next_season(self, elapsed):
        cur_t = elapsed + APP_STATE["apple_offset"]
        ct = cur_t % self.CYCLE_LEN
        target_ct = self.CYCLE_LEN
        for st in self.PHASE_STAMPS:
            if st > ct + 0.4:
                target_ct = st
                break
        APP_STATE["apple_offset"] += (target_ct - ct)
        self.falling_leaves.clear()
        self.dropped_leaf_ids.clear()
        self.fallen_ground_leaves.clear()
        self.snowflakes.clear()

    def _put(self, ch_buf, rgb_buf, x, y, ch, col):
        if self.x1 <= x < self.x2 and 0 <= y < self.rows and not self.bh_mask[y][x]:
            ch_buf[y][x] = ch
            rgb_buf[y][x] = col

    def _draw_wood(self, ch_buf, rgb_buf, tree, grow_lim, fade, winter_frost, golden=False):
        if golden:
            bark_base = (225, 178, 72)
            bark_dark = (175, 128, 42)
        else:
            bark_base = lerp_rgb((175, 110, 58), (132, 128, 145), winter_frost * 0.45)
            bark_dark = lerp_rgb((132, 78, 38), (104, 104, 120), winter_frost * 0.45)
        for tx, ty, tch, gs in tree["trunk"]:
            if gs <= grow_lim:
                col = bark_base if (ty % 2 == 0) else bark_dark
                self._put(ch_buf, rgb_buf, tx, ty, tch, scale_rgb(col, fade))
        for bx, by, bch, gs in tree["branches"]:
            if gs <= grow_lim:
                self._put(ch_buf, rgb_buf, bx, by, bch, scale_rgb(bark_base, fade))

    def render(self, ch_buf, rgb_buf, elapsed, golden=False, paused=False):
        sim_t = elapsed + APP_STATE["apple_offset"]
        gen = int(sim_t // self.CYCLE_LEN)
        ct = sim_t % self.CYCLE_LEN

        if gen != self.gen:
            self.gen = gen
            self.curr_tree = self.next_tree if self.next_tree["gen"] == gen else build_apple_tree(
                gen, self.x1, self.x2, self.ground_y
            )
            self.next_tree = build_apple_tree(gen + 1, self.x1, self.x2, self.ground_y)
            self.falling_leaves.clear()
            self.dropped_leaf_ids.clear()
            self.fallen_ground_leaves.clear()
            self.snowflakes.clear()

        snow_cov = 0.0
        autumn_p = 0.0
        if 7.0 <= ct < 14.5:
            autumn_p = (ct - 7.0) / 7.5
        elif 14.5 <= ct < 21.5:
            autumn_p = 1.0
            snow_cov = min(1.0, (ct - 14.5) / 1.8)
        elif 21.5 <= ct < 24.0:
            snow_cov = max(0.0, 1.0 - (ct - 21.5) / 2.5)

        sun_vis = 1.0 if golden else 0.0
        if not golden:
            if ct < 8.5:
                sun_vis = 1.0 if ct < 7.0 else max(0.0, 1.0 - (ct - 7.0) / 1.5)
            elif ct >= 23.5:
                sun_vis = min(1.0, (ct - 23.5) / 2.5)

        if sun_vis > 0.15:
            sun_x = self.x2 - 6
            sun_y = 2
            sun_col = scale_rgb((255, 240, 115), sun_vis)
            ray_col = scale_rgb((240, 195, 65), sun_vis * (0.75 + 0.25 * math.sin(elapsed * 3.0)))
            self._put(ch_buf, rgb_buf, sun_x, sun_y, "@", sun_col)
            for rdx, rdy, rch in (
                (-2, 0, "-"), (2, 0, "-"), (-1, 0, "="), (1, 0, "="),
                (0, -1, "|"), (0, 1, "|"), (-1, -1, "\\"), (1, -1, "/"),
                (-1, 1, "/"), (1, 1, "\\"),
            ):
                self._put(ch_buf, rgb_buf, sun_x + rdx, sun_y + rdy, rch, ray_col)

        cloud_span = max(20, (self.x2 - self.x1) - 10)
        cloud_x = self.x1 + 2 + int(elapsed * 1.3) % cloud_span
        cloud_col = (245, 215, 130) if golden else lerp_rgb((115, 142, 165), (185, 200, 218), snow_cov)
        for ci, cch in enumerate("~(  )~"):
            if cch != " ":
                self._put(ch_buf, rgb_buf, cloud_x + ci, 1, cch, cloud_col)

        for x in range(self.x1, self.x2):
            if golden:
                grass_col = (235, 192, 62) if (x % 2 == 0) else (188, 142, 40)
                g_ch = "\"" if (x % 3 == 0) else ("'" if (x % 3 == 1) else "*")
            elif snow_cov > 0.05:
                grass_col = lerp_rgb((65, 195, 78), (232, 245, 255), snow_cov)
                g_ch = "~" if snow_cov > 0.55 else ("=" if x % 2 == 0 else ".")
            elif 7.0 <= ct < 14.5:
                grass_col = lerp_rgb((65, 195, 78), (175, 134, 46), autumn_p)
                g_ch = "\"" if (x % 3 == 0) else ("'" if (x % 3 == 1) else ",")
            else:
                grass_col = (72, 212, 86) if (x % 2 == 0) else (48, 168, 62)
                g_ch = "\"" if (x % 3 == 0) else ("'" if (x % 3 == 1) else ",")
            self._put(ch_buf, rgb_buf, x, self.ground_y, g_ch, grass_col)

            if x in self.fallen_ground_leaves and snow_cov < 0.65 and not golden:
                lch, lcol = self.fallen_ground_leaves[x]
                self._put(ch_buf, rgb_buf, x, self.ground_y, lch, lerp_rgb(lcol, (225, 238, 252), snow_cov))

            for sy in range(self.ground_y + 1, self.soil_max_y + 1):
                if sy >= self.rows or self.bh_mask[sy][x]:
                    break
                depth = sy - self.ground_y
                s_ch = "▒" if ((x + sy) % 3 == 0) else "░"
                base_soil = (108, 68, 38) if depth == 1 else (72, 44, 24)
                self._put(ch_buf, rgb_buf, x, sy, s_ch, base_soil)

        tree = self.curr_tree
        sway = int(round(math.sin(elapsed * 1.8) * 0.55))

        def leaf_summer_col(tint):
            if golden:
                shimmer = 0.82 + 0.18 * math.sin(elapsed * 4.5 + tint * 12.0)
                return (int(255 * shimmer), int((185 + 55 * tint) * shimmer), int((38 + 42 * tint) * shimmer))
            return (44 + int(52 * tint), 178 + int(72 * tint), 54 + int(32 * tint))

        if ct < 7.0:
            self._draw_wood(ch_buf, rgb_buf, tree, 1.0, 1.0, 0.0, golden)
            for lx, ly, lch, _, _, tint in tree["leaves"]:
                self._put(ch_buf, rgb_buf, lx + (sway if ly < self.ground_y - 5 else 0), ly, lch, leaf_summer_col(tint))
            if golden:
                for ax, ay in tree["other_apples"] + [tree["hero_apple"]]:
                    self._put(ch_buf, rgb_buf, ax, ay, "@", (255, 250, 175))

        elif ct < 14.5:
            self._draw_wood(ch_buf, rgb_buf, tree, 1.0, 1.0, 0.0, golden)
            color_shift = min(1.0, autumn_p * 1.65)
            drop_thresh = max(0.0, (autumn_p - 0.14) / 0.86)

            for idx, (lx, ly, lch, _, fall_order, tint) in enumerate(tree["leaves"]):
                summer_c = leaf_summer_col(tint)
                if tint < 0.35:
                    aut_c = (248, 206, 46)
                elif tint < 0.72:
                    aut_c = (245, 134, 28)
                else:
                    aut_c = (224, 62, 34)
                leaf_c = summer_c if golden else lerp_rgb(summer_c, aut_c, color_shift)

                if fall_order <= drop_thresh:
                    if not paused and idx not in self.dropped_leaf_ids:
                        self.dropped_leaf_ids.add(idx)
                        if len(self.falling_leaves) < 32:
                            self.falling_leaves.append([
                                float(lx),
                                float(ly),
                                random.uniform(-0.18, 0.28),
                                random.uniform(0.18, 0.34),
                                random.choice(("*", "~", ",", "'")),
                                (255, 225, 85) if golden else aut_c,
                                random.uniform(0.0, math.tau),
                            ])
                else:
                    self._put(ch_buf, rgb_buf, lx, ly, lch, leaf_c)

        elif ct < 21.5:
            self._draw_wood(ch_buf, rgb_buf, tree, 1.0, 1.0, snow_cov, golden)
            if snow_cov > 0.15:
                cap_col = scale_rgb((255, 240, 175) if golden else (238, 248, 255), min(1.0, snow_cov * 1.2))
                for sx, sy, sch in tree["snow_caps"]:
                    self._put(ch_buf, rgb_buf, sx, sy, sch, cap_col)

            if not paused and random.random() < 0.70 and len(self.snowflakes) < 40:
                self.snowflakes.append([
                    float(random.randint(self.x1 + 1, self.x2 - 2)),
                    0.0,
                    random.uniform(0.16, 0.34),
                    random.choice((".", "*", ".", "+")),
                    random.uniform(0.0, math.tau),
                ])

        elif ct < 29.5:
            spring_t = ct - 21.5
            self._draw_wood(ch_buf, rgb_buf, tree, 1.0, 1.0, snow_cov, golden)

            if snow_cov > 0.15:
                cap_col = scale_rgb((225, 242, 255), snow_cov)
                for sx, sy, sch in tree["snow_caps"]:
                    self._put(ch_buf, rgb_buf, sx, sy, sch, cap_col)

            leaf_grow = max(0.0, min(1.0, (spring_t - 0.5) / 4.2))
            for lx, ly, lch, go, _, tint in tree["leaves"]:
                if go <= leaf_grow:
                    age = (leaf_grow - go) * 3.0
                    if spring_t < 3.4 and age < 0.75 and tint > 0.52 and not golden:
                        self._put(ch_buf, rgb_buf, lx, ly, "*", (255, 208, 228))
                    else:
                        self._put(ch_buf, rgb_buf, lx, ly, lch, leaf_summer_col(tint))

            apple_p = max(0.0, min(1.0, (spring_t - 4.0) / 3.2))
            if apple_p > 0.05:
                all_apples = tree["other_apples"] + [tree["hero_apple"]]
                for idx, (ax, ay) in enumerate(all_apples):
                    ap_local = max(0.0, min(1.0, apple_p * 1.35 - idx * 0.07))
                    if ap_local > 0.15:
                        a_ch = "o" if ap_local < 0.55 else ("@" if idx == len(all_apples) - 1 else "O")
                        a_col = (255, 250, 165) if golden else lerp_rgb((160, 220, 62), (255, 38, 46), ap_local)
                        self._put(ch_buf, rgb_buf, ax, ay, a_ch, a_col)

        elif ct < 34.5:
            drop_t = ct - 29.5
            old_fade = 1.0 if drop_t < 2.1 else max(0.0, 1.0 - (drop_t - 2.1) / 2.7)

            if old_fade > 0.05:
                self._draw_wood(ch_buf, rgb_buf, tree, 1.0, old_fade, 0.0, golden)
                for lx, ly, lch, _, _, tint in tree["leaves"]:
                    self._put(ch_buf, rgb_buf, lx, ly, lch, scale_rgb(leaf_summer_col(tint), old_fade))
                for ax, ay in tree["other_apples"]:
                    self._put(ch_buf, rgb_buf, ax, ay, "O", scale_rgb((255, 245, 145) if golden else (252, 42, 48), old_fade))

            hx0, hy0 = tree["hero_apple"]
            tx_land = tree["next_cx"]
            apple_c = (255, 248, 155) if golden else (255, 44, 52)

            if drop_t < 1.7:
                u = drop_t / 1.7
                ax = hx0 + (tx_land - hx0) * (u ** 0.85)
                ay = hy0 + (self.ground_y - hy0) * (u * u)
                self._put(ch_buf, rgb_buf, int(round(ax)), int(round(ay)), "@", apple_c)
            elif drop_t < 2.3:
                u = (drop_t - 1.7) / 0.6
                bounce = math.sin(u * math.pi) * 1.2
                self._put(ch_buf, rgb_buf, tx_land, int(round(self.ground_y - bounce)), "@", apple_c)
            else:
                u = min(1.0, (drop_t - 2.3) / 2.5)
                depth_y = self.ground_y + min(2, int(round(u * 2.2)))
                seed_ch = "@" if u < 0.35 else ("o" if u < 0.72 else "*")
                seed_col = lerp_rgb(apple_c, (185, 250, 100), u)
                self._put(ch_buf, rgb_buf, tx_land, depth_y, seed_ch, seed_col)
                if u > 0.65:
                    self._put(ch_buf, rgb_buf, tx_land - 1, depth_y, ".", (150, 210, 82))
                    self._put(ch_buf, rgb_buf, tx_land + 1, depth_y, ".", (150, 210, 82))

        else:
            grow_t = (ct - 34.5) / 5.5
            ntree = self.next_tree
            ncx = ntree["cx"]

            if grow_t < 0.25:
                self._put(ch_buf, rgb_buf, ncx, self.ground_y + 1, "*", (255, 235, 110) if golden else (175, 245, 95))
                self._put(ch_buf, rgb_buf, ncx, self.ground_y, "|", (245, 215, 95) if golden else (92, 232, 82))
                if grow_t > 0.10:
                    self._put(ch_buf, rgb_buf, ncx, self.ground_y - 1, "Y", (255, 235, 125) if golden else (115, 245, 96))
            else:
                wood_p = min(1.0, (grow_t - 0.15) / 0.52)
                self._draw_wood(ch_buf, rgb_buf, ntree, wood_p, 1.0, 0.0, golden)

                canopy_p = max(0.0, min(1.0, (grow_t - 0.50) / 0.48))
                if canopy_p > 0.0:
                    for lx, ly, lch, go, _, tint in ntree["leaves"]:
                        if go <= canopy_p:
                            self._put(ch_buf, rgb_buf, lx, ly, lch, leaf_summer_col(tint))

        # Золотые искры в режиме Y (Золотой урожай)
        if golden:
            if not paused and random.random() < 0.45 and len(self.gold_sparks) < 22:
                self.gold_sparks.append([
                    float(random.randint(self.x1 + 2, self.x2 - 3)),
                    float(random.randint(1, max(2, self.ground_y - 4))),
                    random.uniform(0.10, 0.24),
                    random.choice(("*", "+", ".", "'")),
                ])
            alive_gs = []
            for gs in self.gold_sparks:
                if not paused:
                    gs[1] += gs[2]
                ix, iy = int(round(gs[0])), int(round(gs[1]))
                if iy < self.ground_y:
                    self._put(ch_buf, rgb_buf, ix, iy, gs[3], (255, 238, 125))
                    alive_gs.append(gs)
            self.gold_sparks = alive_gs
        else:
            self.gold_sparks.clear()

        alive_leaves = []
        for lf in self.falling_leaves:
            if not paused:
                lf[0] += lf[2] + math.sin(elapsed * 3.5 + lf[6]) * 0.22
                lf[1] += lf[3]
            ix = int(round(lf[0]))
            iy = int(round(lf[1]))
            if iy >= self.ground_y:
                if self.x1 <= ix < self.x2:
                    self.fallen_ground_leaves[ix] = (lf[4], lf[5])
            elif self.x1 <= ix < self.x2:
                self._put(ch_buf, rgb_buf, ix, iy, lf[4], lf[5])
                alive_leaves.append(lf)
        self.falling_leaves = alive_leaves

        alive_snow = []
        for sf in self.snowflakes:
            if not paused:
                sf[0] += math.sin(elapsed * 2.2 + sf[4]) * 0.16
                sf[1] += sf[2]
            ix = int(round(sf[0]))
            iy = int(round(sf[1]))
            if iy < self.ground_y and self.x1 <= ix < self.x2:
                self._put(ch_buf, rgb_buf, ix, iy, sf[3], (255, 238, 155) if golden else (232, 244, 255))
                alive_snow.append(sf)
        self.snowflakes = alive_snow


# ==============================================================================
# ПРАВАЯ ВЕРХНЯЯ ЗОНА: КИБЕР-HUD (ЧАСЫ + CPU/RAM/SSD/ПИТАНИЕ/ГРАФИК)
# ==============================================================================
def ft_to_int(ft):
    return (ft.dwHighDateTime << 32) | ft.dwLowDateTime


class CyberHudZone:
    def __init__(self, x1, x2, y_max, bh_mask):
        self.x1 = x1
        self.x2 = x2
        self.y_max = y_max
        self.bh_mask = bh_mask

        zone_w = max(28, x2 - x1)
        self.card_w = min(48, max(36, zone_w - 4))
        self.card_h = min(18, max(15, y_max - 2))
        self.card_x = max(x1 + 1, x2 - self.card_w - 2)
        self.card_y = max(1, (y_max - self.card_h) // 2)

        self.prev_cpu = None
        self.cpu_pct = 0.0
        self.ram_pct = 0
        self.ram_used_gb = 0.0
        self.ram_total_gb = 0.0
        self.disk_pct = 0
        self.disk_free_gb = 0.0
        self.pwr_text = "AC ONLINE"
        self.pwr_col = (95, 240, 175)
        self.uptime_str = "00:00"

        self.hist_len = max(16, self.card_w - 12)
        self.cpu_history = [4.0] * self.hist_len
        self.last_stat_poll = -10.0
        self.last_disk_poll = -100.0
        self._poll_system(0.0)

    def _put(self, ch_buf, rgb_buf, x, y, ch, col):
        if self.x1 <= x < self.x2 and 0 <= y < self.y_max and not self.bh_mask[y][x]:
            ch_buf[y][x] = ch
            rgb_buf[y][x] = col

    def _draw_text(self, ch_buf, rgb_buf, x, y, text, col, max_x=None):
        lim = self.x2 if max_x is None else min(self.x2, max_x)
        for i, ch in enumerate(text):
            xx = x + i
            if xx >= lim:
                break
            self._put(ch_buf, rgb_buf, xx, y, ch, col)

    def _draw_bar(self, ch_buf, rgb_buf, x, y, width, pct, col_full, col_empty):
        filled = int(round((max(0.0, min(100.0, pct)) / 100.0) * width))
        for i in range(width):
            if i < filled:
                self._put(ch_buf, rgb_buf, x + i, y, "█", col_full)
            else:
                self._put(ch_buf, rgb_buf, x + i, y, "░", col_empty)

    def _load_color(self, pct):
        if pct < 50.0:
            return lerp_rgb((45, 232, 255), (85, 250, 155), pct / 50.0)
        if pct < 80.0:
            return lerp_rgb((245, 215, 70), (255, 138, 45), (pct - 50.0) / 30.0)
        return (255, 68, 82)

    def _poll_system(self, elapsed):
        try:
            idle_ft, kern_ft, user_ft = FILETIME(), FILETIME(), FILETIME()
            if kernel32.GetSystemTimes(ctypes.byref(idle_ft), ctypes.byref(kern_ft), ctypes.byref(user_ft)):
                cur = (ft_to_int(idle_ft), ft_to_int(kern_ft), ft_to_int(user_ft))
                if self.prev_cpu is not None:
                    d_idle = cur[0] - self.prev_cpu[0]
                    d_kern = cur[1] - self.prev_cpu[1]
                    d_user = cur[2] - self.prev_cpu[2]
                    total = d_kern + d_user
                    if total > 0:
                        busy = max(0, total - d_idle)
                        self.cpu_pct = max(0.0, min(100.0, (busy / float(total)) * 100.0))
                self.prev_cpu = cur
        except Exception:
            pass

        self.cpu_history.pop(0)
        self.cpu_history.append(self.cpu_pct)

        try:
            mem = MEMORYSTATUSEX()
            mem.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            if kernel32.GlobalMemoryStatusEx(ctypes.byref(mem)):
                self.ram_pct = int(mem.dwMemoryLoad)
                total_gb = mem.ullTotalPhys / (1024.0 ** 3)
                avail_gb = mem.ullAvailPhys / (1024.0 ** 3)
                self.ram_total_gb = total_gb
                self.ram_used_gb = max(0.0, total_gb - avail_gb)
        except Exception:
            pass

        try:
            ps = SYSTEM_POWER_STATUS()
            if kernel32.GetSystemPowerStatus(ctypes.byref(ps)):
                if ps.BatteryFlag == 128 or ps.BatteryLifePercent == 255:
                    self.pwr_text = "AC ONLINE"
                    self.pwr_col = (95, 240, 175)
                else:
                    pct = int(ps.BatteryLifePercent)
                    if ps.ACLineStatus == 1:
                        self.pwr_text = f"AC {pct:3d}%+"
                        self.pwr_col = (95, 245, 165)
                    else:
                        self.pwr_text = f"BAT {pct:3d}%"
                        self.pwr_col = (255, 85, 85) if pct <= 20 else (255, 212, 85)
        except Exception:
            pass

        try:
            up_sec = int(kernel32.GetTickCount64() // 1000)
            days, rem = divmod(up_sec, 86400)
            hrs, rem = divmod(rem, 3600)
            mins, _ = divmod(rem, 60)
            self.uptime_str = f"{days}d {hrs:02d}:{mins:02d}" if days > 0 else f"{hrs:02d}:{mins:02d}"
        except Exception:
            pass

        if elapsed - self.last_disk_poll >= 15.0:
            self.last_disk_poll = elapsed
            try:
                free_b = ctypes.c_uint64(0)
                total_b = ctypes.c_uint64(0)
                tfree_b = ctypes.c_uint64(0)
                if kernel32.GetDiskFreeSpaceExW(
                    "C:\\", ctypes.byref(free_b), ctypes.byref(total_b), ctypes.byref(tfree_b)
                ):
                    t_gb = total_b.value / (1024.0 ** 3)
                    f_gb = free_b.value / (1024.0 ** 3)
                    self.disk_free_gb = f_gb
                    if t_gb > 0:
                        self.disk_pct = int(round(((t_gb - f_gb) / t_gb) * 100.0))
            except Exception:
                pass

    def render(self, ch_buf, rgb_buf, elapsed, real_elapsed, mx, my, cursor_col, cursor_row):
        if real_elapsed - self.last_stat_poll >= 0.75:
            self.last_stat_poll = real_elapsed
            self._poll_system(real_elapsed)

        in_zone = (self.x1 <= cursor_col < self.x2) and (0 <= cursor_row < self.y_max)
        boost = 1.18 if in_zone else 1.0

        scan_y = (elapsed * 4.5) % max(1, self.y_max)
        for y in range(0, self.y_max):
            dist_scan = abs(y - scan_y)
            scan_glow = max(0.0, 1.0 - dist_scan / 2.6)
            for x in range(self.x1, self.x2):
                if self.bh_mask[y][x]:
                    continue
                if (x % 4 == 0) and (y % 2 == 0):
                    br = 0.28 + 0.55 * scan_glow
                    self._put(
                        ch_buf,
                        rgb_buf,
                        x,
                        y,
                        "+" if scan_glow > 0.65 else "·",
                        scale_rgb((42, 138, 178), br * (1.2 if in_zone else 1.0)),
                    )

        cx, cy = self.card_x, self.card_y
        cw, ch = self.card_w, self.card_h
        inner_r = cx + cw - 1

        border_col = (58, 224, 255) if in_zone else (36, 168, 212)
        sep_col = (28, 96, 132)
        label_col = (128, 205, 232)
        dim_col = (52, 92, 118)

        for dy in range(ch):
            yy = cy + dy
            for dx in range(cw):
                xx = cx + dx
                if self.bh_mask[yy][xx]:
                    continue
                if dy == 0:
                    c = "╔" if dx == 0 else ("╗" if dx == cw - 1 else "═")
                    self._put(ch_buf, rgb_buf, xx, yy, c, border_col)
                elif dy == ch - 1:
                    c = "╚" if dx == 0 else ("╝" if dx == cw - 1 else "═")
                    self._put(ch_buf, rgb_buf, xx, yy, c, border_col)
                elif dx == 0 or dx == cw - 1:
                    self._put(ch_buf, rgb_buf, xx, yy, "║", border_col)
                else:
                    self._put(ch_buf, rgb_buf, xx, yy, " ", (0, 0, 0))

        pulse_dot = "◉" if (int(real_elapsed * 2.5) % 2 == 0) else "○"
        snd_tag = "SFX:ON" if APP_STATE["sound_on"] else "SFX:OFF"
        hdr = f"[ {pulse_dot} HUD | {snd_tag} | F12 ]"
        self._draw_text(ch_buf, rgb_buf, cx + 2, cy, hdr, (145, 248, 255), inner_r)

        now_dt = datetime.datetime.now()
        wd = RU_WEEKDAYS[now_dt.weekday()]
        mon = RU_MONTHS[now_dt.month]
        date_str = f"{wd}, {now_dt.day:02d} {mon} {now_dt.year}"
        up_str = f"UP {self.uptime_str}"

        self._draw_text(ch_buf, rgb_buf, cx + 2, cy + 1, date_str, (195, 232, 255), inner_r)
        self._draw_text(ch_buf, rgb_buf, inner_r - len(up_str) - 1, cy + 1, up_str, (115, 225, 195), inner_r)

        for dx in range(1, cw - 1):
            self._put(ch_buf, rgb_buf, cx + dx, cy + 2, "─", sep_col)

        colon_ch = ":" if (now_dt.microsecond < 550000) else " "
        hm_str = f"{now_dt.hour:02d}{colon_ch}{now_dt.minute:02d}"
        clock_x = cx + max(2, (cw - 31) // 2)
        clock_y = cy + 3

        cur_x = clock_x
        for ch_digit in hm_str:
            glyph = BIG_CLOCK_DIGITS.get(ch_digit, BIG_CLOCK_DIGITS[" "])
            w_g = len(glyph[0])
            for r_i, g_row in enumerate(glyph):
                grad_t = r_i / 4.0
                d_col = lerp_rgb((228, 252, 255), (38, 208, 255), grad_t)
                if ch_digit == ":":
                    d_col = (255, 212, 85)
                d_col = tuple(min(255, int(c * boost)) for c in d_col)
                for c_i, g_ch in enumerate(g_row):
                    if g_ch != " ":
                        self._put(ch_buf, rgb_buf, cur_x + c_i, clock_y + r_i, g_ch, d_col)
            cur_x += w_g + 1

        sec_str = f":{now_dt.second:02d}"
        self._draw_text(ch_buf, rgb_buf, cur_x, clock_y + 3, sec_str, (255, 212, 85), inner_r)
        self._draw_text(ch_buf, rgb_buf, cur_x, clock_y + 1, "SEC", dim_col, inner_r)

        day_pct = ((now_dt.hour * 3600 + now_dt.minute * 60 + now_dt.second) / 86400.0) * 100.0
        day_row = cy + 8
        bar_w_day = max(10, cw - 15)
        self._draw_text(ch_buf, rgb_buf, cx + 2, day_row, "DAY", label_col, inner_r)
        self._draw_bar(ch_buf, rgb_buf, cx + 6, day_row, bar_w_day, day_pct, (68, 188, 255), (26, 48, 68))
        self._draw_text(ch_buf, rgb_buf, cx + 7 + bar_w_day, day_row, f"{int(day_pct):2d}%", (165, 220, 255), inner_r)

        for dx in range(1, cw - 1):
            self._put(ch_buf, rgb_buf, cx + dx, cy + 9, "─", sep_col)

        cpu_col = self._load_color(self.cpu_pct)
        cpu_row = cy + 10
        bar_w_stat = max(10, cw - 23)
        self._draw_text(ch_buf, rgb_buf, cx + 2, cpu_row, f"CPU {int(round(self.cpu_pct)):3d}%", cpu_col, inner_r)
        self._draw_bar(ch_buf, rgb_buf, cx + 11, cpu_row, bar_w_stat, self.cpu_pct, cpu_col, (24, 42, 56))
        self._draw_text(ch_buf, rgb_buf, cx + 12 + bar_w_stat, cpu_row, "LIVE", (85, 235, 165), inner_r)

        g_top = cy + 11
        g_bot = cy + 12
        self._draw_text(ch_buf, rgb_buf, cx + 2, g_top, "100%", dim_col, inner_r)
        self._draw_text(ch_buf, rgb_buf, cx + 2, g_bot, "  0%", dim_col, inner_r)

        gx0 = cx + 7
        samples = self.cpu_history[-(cw - 9):]
        for idx, val in enumerate(samples):
            v = max(0.0, min(100.0, val))
            s_col = self._load_color(v)
            if v <= 50.0:
                lvl = max(1, int(round((v / 50.0) * 8)))
                self._put(ch_buf, rgb_buf, gx0 + idx, g_bot, SPARK_BLOCKS[lvl], s_col)
                self._put(ch_buf, rgb_buf, gx0 + idx, g_top, "·", (20, 38, 52))
            else:
                lvl = max(1, int(round(((v - 50.0) / 50.0) * 8)))
                self._put(ch_buf, rgb_buf, gx0 + idx, g_bot, "█", lerp_rgb((45, 232, 255), s_col, 0.5))
                self._put(ch_buf, rgb_buf, gx0 + idx, g_top, SPARK_BLOCKS[lvl], s_col)

        ram_row = cy + 13
        ram_col = self._load_color(float(self.ram_pct))
        ram_info = f"{self.ram_used_gb:.1f}/{self.ram_total_gb:.0f}G"
        self._draw_text(ch_buf, rgb_buf, cx + 2, ram_row, f"RAM {self.ram_pct:3d}%", ram_col, inner_r)
        self._draw_bar(ch_buf, rgb_buf, cx + 11, ram_row, bar_w_stat, self.ram_pct, ram_col, (24, 42, 56))
        self._draw_text(ch_buf, rgb_buf, cx + 12 + bar_w_stat, ram_row, ram_info, (185, 222, 245), inner_r)

        if ch >= 17:
            ssd_row = cy + 14
            ssd_col = self._load_color(float(self.disk_pct))
            ssd_info = f"{int(round(self.disk_free_gb))}G FREE"
            self._draw_text(ch_buf, rgb_buf, cx + 2, ssd_row, f"SSD {self.disk_pct:3d}%", ssd_col, inner_r)
            self._draw_bar(ch_buf, rgb_buf, cx + 11, ssd_row, bar_w_stat, self.disk_pct, ssd_col, (24, 42, 56))
            self._draw_text(ch_buf, rgb_buf, cx + 12 + bar_w_stat, ssd_row, ssd_info, (175, 215, 240), inner_r)

        if ch >= 18:
            for dx in range(1, cw - 1):
                self._put(ch_buf, rgb_buf, cx + dx, cy + 15, "─", sep_col)
            foot_y = cy + 16
            self._draw_text(ch_buf, rgb_buf, cx + 2, foot_y, f"PWR: {self.pwr_text}", self.pwr_col, inner_r)
            cur_txt = f"CUR {mx:4d},{my:4d}"
            self._draw_text(
                ch_buf,
                rgb_buf,
                inner_r - len(cur_txt) - 1,
                foot_y,
                cur_txt,
                (155, 238, 255) if in_zone else dim_col,
                inner_r,
            )


# ==============================================================================
# НИЖНЯЯ БОЛЬШАЯ ЗОНА: НОЧНОЙ ЛЕС + F11 КРОВАВАЯ ЛУНА + U НЛО С ЛУЧОМ
# ==============================================================================
class NightForestZone:
    def __init__(self, cols, rows, aspect, split_mid_y, bh_mask):
        self.cols = cols
        self.rows = rows
        self.aspect = aspect
        self.split_mid_y = split_mid_y
        self.bh_mask = bh_mask

        rng = random.Random(7741)
        self.ground_y = rows - 2

        self.mountain_y = []
        for x in range(cols):
            wave = (
                math.sin(x * 0.055 + 0.4) * 2.6
                + math.sin(x * 0.12 - 1.1) * 1.4
                + math.cos(x * 0.025) * 1.8
            )
            my = int(rows * 0.74 - wave)
            self.mountain_y.append(max(split_mid_y + 4, min(rows - 6, my)))

        self.moon_cx = int(cols * 0.87)
        self.moon_cy = split_mid_y + max(4, int((rows - split_mid_y) * 0.24))
        self.moon_r = max(3.6, min(5.4, (rows - split_mid_y) * 0.20 * aspect * 0.52))
        self.moon_cells = []
        self.moon_halo = []

        my_lo = max(split_mid_y + 1, int(self.moon_cy - self.moon_r / aspect) - 3)
        my_hi = min(rows - 4, int(self.moon_cy + self.moon_r / aspect) + 3)
        mx_lo = max(1, int(self.moon_cx - self.moon_r) - 5)
        mx_hi = min(cols - 2, int(self.moon_cx + self.moon_r) + 5)

        for y in range(my_lo, my_hi + 1):
            for x in range(mx_lo, mx_hi + 1):
                if bh_mask[y][x]:
                    continue
                dx = x - self.moon_cx
                dy = (y - self.moon_cy) * aspect
                d = math.hypot(dx, dy)
                if d <= self.moon_r:
                    crater = math.sin(dx * 1.3 + dy * 0.9) * math.cos(dx * 0.7 - dy * 1.2)
                    shade = 1.0 - max(0.0, (dx / self.moon_r + 0.25) * 0.22)
                    if crater > 0.55:
                        m_ch = "o"
                        m_col = (198, 210, 232)
                    elif d > self.moon_r * 0.84:
                        m_ch = "O"
                        m_col = (224, 234, 250)
                    else:
                        m_ch = "@" if shade > 0.90 else "#"
                        m_col = (246, 250, 255)
                    self.moon_cells.append((x, y, m_ch, m_col))
                elif d <= self.moon_r * 1.65:
                    if (x + y) % 2 == 0 and rng.random() < 0.45:
                        fade = 1.0 - (d - self.moon_r) / (self.moon_r * 0.65)
                        h_ch = ":" if fade > 0.55 else "."
                        self.moon_halo.append((x, y, h_ch, fade))

        self.stars = []
        star_chars = (".", ".", "'", "`", "+", "*")
        star_cols = (
            (215, 230, 255),
            (245, 245, 255),
            (180, 205, 255),
            (255, 242, 205),
            (165, 195, 235),
        )
        attempts = 0
        while len(self.stars) < 135 and attempts < 2200:
            attempts += 1
            sx = rng.randint(1, cols - 2)
            sy = rng.randint(split_mid_y + 1, rows - 6)
            if bh_mask[sy][sx]:
                continue
            if sy >= self.mountain_y[sx] - 1:
                continue
            if math.hypot(sx - self.moon_cx, (sy - self.moon_cy) * aspect) < self.moon_r * 1.55:
                continue
            self.stars.append((
                sx,
                sy,
                rng.choice(star_chars),
                rng.choice(star_cols),
                rng.uniform(0.0, math.tau),
                rng.uniform(1.2, 3.8),
                rng.uniform(0.45, 1.0),
            ))

        self.camp_x = max(14, int(cols * 0.18))
        self.pond_x1 = max(int(cols * 0.78), self.moon_cx - 10)
        self.pond_x2 = min(cols - 5, self.moon_cx + 10)

        self.bg_trees = []
        self.fg_trees = []

        def add_pine(target_list, tx, base_y, h, is_fg, tint):
            phase = rng.uniform(0.0, math.tau)
            trunk_h = 2 if h >= 8 else 1
            crown_h = max(3, h - trunk_h)

            bark_c = (78, 52, 34) if is_fg else (44, 34, 32)
            for ty in range(base_y - trunk_h + 1, base_y + 1):
                if 0 <= ty < rows and 0 <= tx < cols and not bh_mask[ty][tx]:
                    if is_fg:
                        target_list.append((tx, ty, "|", bark_c, False, phase))
                    else:
                        target_list.append((tx, ty, "|", bark_c))

            top_y = base_y - h + 1
            for row_i in range(crown_h):
                yy = top_y + row_i
                if yy <= split_mid_y or yy >= rows:
                    continue
                half_w = int((row_i * 0.72) + (0.6 if (row_i % 2 == 1) else 0.0))
                if row_i == 0:
                    half_w = 0

                for dx in range(-half_w, half_w + 1):
                    xx = tx + dx
                    if not (0 <= xx < cols) or bh_mask[yy][xx]:
                        continue
                    if row_i == 0:
                        ch = "^"
                    elif dx == -half_w:
                        ch = "/"
                    elif dx == half_w:
                        ch = "\\"
                    else:
                        ch = rng.choice(("*", "^", "#", "v", "+")) if is_fg else rng.choice((":", "*", "#"))

                    moon_lit = 1.0 if (dx >= half_w - 1 and is_fg) else 0.0
                    if is_fg:
                        base_g = (
                            18 + int(18 * tint) + int(24 * moon_lit),
                            68 + int(48 * tint) + int(36 * moon_lit),
                            48 + int(28 * tint) + int(32 * moon_lit),
                        )
                        target_list.append((xx, yy, ch, base_g, row_i <= 1, phase))
                    else:
                        base_g = (
                            12 + int(10 * tint),
                            36 + int(24 * tint),
                            44 + int(22 * tint),
                        )
                        target_list.append((xx, yy, ch, base_g))

        x = 2
        while x < cols - 2:
            if abs(x - self.camp_x) < 7 or (self.pond_x1 - 2 <= x <= self.pond_x2 + 2):
                x += rng.randint(5, 8)
                continue
            in_center = (cols * 0.30 <= x <= cols * 0.70)
            max_h = 7 if in_center else 13
            min_h = 4 if in_center else 7
            add_pine(self.bg_trees, x, self.ground_y, rng.randint(min_h, max_h), False, rng.random())
            x += rng.randint(4, 7)

        x = 4
        while x < cols - 3:
            if abs(x - self.camp_x) < 6 or (self.pond_x1 - 1 <= x <= self.pond_x2 + 1):
                x += rng.randint(6, 9)
                continue
            in_center = (cols * 0.32 <= x <= cols * 0.68)
            max_h = 8 if in_center else 15
            min_h = 5 if in_center else 8
            add_pine(self.fg_trees, x, self.ground_y, rng.randint(min_h, max_h), True, rng.random())
            x += rng.randint(6, 11)

        self.floor_cells = []
        for x in range(cols):
            if self.pond_x1 <= x <= self.pond_x2:
                continue
            gch = rng.choice(("\"", "'", ",", ".", "v", "w"))
            gcol = (24, 96, 52) if (x % 2 == 0) else (16, 72, 42)
            self.floor_cells.append((x, self.ground_y, gch, gcol))
            if self.ground_y + 1 < rows:
                sch = rng.choice((".", "_", "-", ","))
                self.floor_cells.append((x, self.ground_y + 1, sch, (18, 42, 32)))

        self.fireflies = []
        for _ in range(30):
            fx = rng.uniform(3.0, cols - 4.0)
            fy = rng.uniform(rows * 0.72, self.ground_y - 0.5)
            self.fireflies.append([
                fx,
                fy,
                rng.uniform(-0.18, 0.18),
                rng.uniform(-0.08, 0.08),
                rng.uniform(0.0, math.tau),
                rng.uniform(2.2, 5.0),
            ])

        self.sparks = []
        self.shooting_stars = []
        self.next_shoot_at = 4.5
        self.eyes_pos = [
            (int(cols * 0.07), self.ground_y - 1, 1.2),
            (int(cols * 0.52), self.ground_y - 1, 5.7),
            (int(cols * 0.71), self.ground_y - 1, 9.4),
        ]
        self.blood_eyes = [
            (int(cols * p), self.ground_y - rng.randint(1, 3), rng.uniform(0.0, 9.0))
            for p in (0.04, 0.11, 0.27, 0.36, 0.44, 0.59, 0.66, 0.75, 0.94)
        ]

    def _put(self, ch_buf, rgb_buf, x, y, ch, col):
        if 0 <= x < self.cols and self.split_mid_y < y < self.rows and not self.bh_mask[y][x]:
            ch_buf[y][x] = ch
            rgb_buf[y][x] = col

    def render(self, ch_buf, rgb_buf, elapsed, blood_moon=False, ufo_prog=-1.0, paused=False):
        for sx, sy, sch, base_col, ph, spd, base_b in self.stars:
            tw = 0.45 + 0.55 * math.sin(elapsed * spd + ph)
            br = min(1.0, base_b * (0.40 + 0.60 * tw))
            if br > 0.22:
                ch_draw = "*" if (sch == "+" and tw > 0.88) else sch
                sc = lerp_rgb(base_col, (255, 115, 115), 0.50) if blood_moon else base_col
                self._put(ch_buf, rgb_buf, sx, sy, ch_draw, scale_rgb(sc, br))

        max_shoots = 5 if blood_moon else 1
        if not paused and len(self.shooting_stars) < max_shoots and elapsed >= self.next_shoot_at:
            from_left = random.random() < 0.5
            sx = random.uniform(4.0, self.cols * 0.28) if from_left else random.uniform(self.cols * 0.68, self.cols * 0.94)
            sy = float(self.split_mid_y + random.randint(2, 5))
            vx = random.uniform(1.6, 2.5) if from_left else random.uniform(-2.5, -1.6)
            self.shooting_stars.append([sx, sy, vx, random.uniform(0.32, 0.58), 14])
            self.next_shoot_at = elapsed + (random.uniform(0.35, 0.85) if blood_moon else random.uniform(6.0, 12.0))

        alive_shoots = []
        for ss in self.shooting_stars:
            ix, iy = int(round(ss[0])), int(round(ss[1]))
            self._put(ch_buf, rgb_buf, ix, iy, "*", (255, 220, 220) if blood_moon else (255, 255, 255))
            for step in range(1, 5):
                tx = int(round(ss[0] - ss[2] * step * 0.55))
                ty = int(round(ss[1] - ss[3] * step * 0.55))
                fade = 1.0 - step * 0.22
                tail_ch = "-" if step < 3 else "."
                t_col = (255, 72, 85) if blood_moon else (170, 220, 255)
                self._put(ch_buf, rgb_buf, tx, ty, tail_ch, scale_rgb(t_col, fade))
            if not paused:
                ss[0] += ss[2]
                ss[1] += ss[3]
                ss[4] -= 1
            if ss[4] > 0 and ss[1] < self.ground_y - 3 and 1 <= ss[0] < self.cols - 1:
                alive_shoots.append(ss)
        self.shooting_stars = alive_shoots

        moon_pulse = 0.88 + 0.12 * math.sin(elapsed * 1.4)
        halo_base = (210, 32, 42) if blood_moon else (95, 130, 195)
        for hx, hy, hch, fade in self.moon_halo:
            self._put(ch_buf, rgb_buf, hx, hy, hch, scale_rgb(halo_base, fade * 0.85 * moon_pulse))
        for mx, my, mch, mcol in self.moon_cells:
            mc = (240, 38, 48) if (blood_moon and mch in "@#") else ((178, 22, 32) if blood_moon else mcol)
            self._put(ch_buf, rgb_buf, mx, my, mch, mc)

        for x in range(self.cols):
            my = self.mountain_y[x]
            if self.split_mid_y < my < self.ground_y and not self.bh_mask[my][x]:
                m_c1 = (72, 22, 34) if blood_moon else (28, 40, 74)
                m_c2 = (44, 14, 22) if blood_moon else (18, 28, 52)
                self._put(ch_buf, rgb_buf, x, my, "^" if (x % 3 == 0) else "~", m_c1)
                if my + 1 < self.ground_y and (x % 2 == 0):
                    self._put(ch_buf, rgb_buf, x, my + 1, ":", m_c2)

        for tx, ty, tch, tcol in self.bg_trees:
            tc = lerp_rgb(tcol, (68, 18, 26), 0.45) if blood_moon else tcol
            self._put(ch_buf, rgb_buf, tx, ty, tch, tc)

        wind_base = math.sin(elapsed * 1.35)
        for tx, ty, tch, tcol, is_tip, ph in self.fg_trees:
            dx = int(round(math.sin(elapsed * 1.5 + ph) * 0.52)) if (is_tip and abs(wind_base) > 0.4) else 0
            tc = lerp_rgb(tcol, (105, 28, 34), 0.38) if blood_moon else tcol
            self._put(ch_buf, rgb_buf, tx + dx, ty, tch, tc)

        for fx, fy, fch, fcol in self.floor_cells:
            self._put(ch_buf, rgb_buf, fx, fy, fch, fcol)

        for x in range(self.pond_x1, self.pond_x2 + 1):
            shimmer = 0.5 + 0.5 * math.sin(elapsed * 3.8 + x * 0.85)
            near_moon_x = abs(x - self.moon_cx) <= 4
            if near_moon_x and shimmer > 0.45:
                wch = "=" if shimmer > 0.78 else "~"
                if blood_moon:
                    wcol = (255, 78, 86) if shimmer > 0.75 else (185, 34, 42)
                else:
                    wcol = (195, 220, 255) if shimmer > 0.75 else (115, 160, 225)
            else:
                wch = "~" if ((x + int(elapsed * 2)) % 3 == 0) else "-"
                wcol = (84, 24, 34) if blood_moon else (34, 72, 128)
            self._put(ch_buf, rgb_buf, x, self.ground_y, wch, wcol)
            if self.ground_y + 1 < self.rows:
                self._put(ch_buf, rgb_buf, x, self.ground_y + 1, "~" if near_moon_x else ".", (56, 18, 26) if blood_moon else (24, 52, 96))

        cx = self.camp_x
        gy = self.ground_y
        for dx, ch in ((-2, "/"), (-1, "="), (0, "#"), (1, "="), (2, "\\")):
            self._put(ch_buf, rgb_buf, cx + dx, gy, ch, (125, 68, 34))
        f_flick = int(elapsed * 11) % 3
        self._put(ch_buf, rgb_buf, cx - 1, gy - 1, "(" if f_flick != 1 else "/", (255, 118, 24))
        self._put(ch_buf, rgb_buf, cx, gy - 1, "@" if f_flick == 0 else "#", (255, 215, 68))
        self._put(ch_buf, rgb_buf, cx + 1, gy - 1, ")" if f_flick != 2 else "\\", (255, 118, 24))
        self._put(ch_buf, rgb_buf, cx + (f_flick - 1), gy - 2, "^" if f_flick % 2 == 0 else "*", (255, 165, 38))

        if not paused and random.random() < 0.35 and len(self.sparks) < 8:
            self.sparks.append([
                float(cx + random.uniform(-1.0, 1.0)),
                float(gy - 2),
                random.uniform(-0.12, 0.14),
                random.uniform(-0.32, -0.18),
                random.randint(10, 22),
            ])
        alive_sparks = []
        for sp in self.sparks:
            if not paused:
                sp[0] += sp[2] + math.sin(elapsed * 5.0 + sp[4]) * 0.10
                sp[1] += sp[3]
                sp[4] -= 1
            if sp[4] > 0:
                fade = min(1.0, sp[4] / 14.0)
                s_ch = "*" if sp[4] > 10 else "."
                self._put(ch_buf, rgb_buf, int(round(sp[0])), int(round(sp[1])), s_ch, scale_rgb((255, 165, 45), fade))
                alive_sparks.append(sp)
        self.sparks = alive_sparks

        active_eyes = (self.eyes_pos + self.blood_eyes) if blood_moon else self.eyes_pos
        eye_col = (255, 36, 46) if blood_moon else (245, 225, 110)
        for ex, ey, offset in active_eyes:
            cyc = (elapsed + offset) % (5.5 if blood_moon else 11.0)
            if 0.0 <= cyc <= (3.2 if blood_moon else 2.4) and not (0.9 <= cyc <= 1.12):
                self._put(ch_buf, rgb_buf, ex, ey, "o", eye_col)
                self._put(ch_buf, rgb_buf, ex + 2, ey, "o", eye_col)

        for ff in self.fireflies:
            if not paused:
                ff[0] += ff[2] + math.sin(elapsed * 1.4 + ff[4]) * 0.14
                ff[1] += ff[3] + math.cos(elapsed * 1.7 + ff[4]) * 0.06
                if ff[0] < 2.0:
                    ff[0] = float(self.cols - 3)
                elif ff[0] > self.cols - 3:
                    ff[0] = 2.0
                min_fy = float(self.split_mid_y + 4)
                max_fy = float(self.ground_y - 1)
                if ff[1] < min_fy:
                    ff[1] = min_fy
                    ff[3] = abs(ff[3])
                elif ff[1] > max_fy:
                    ff[1] = max_fy
                    ff[3] = -abs(ff[3])

            glow = 0.5 + 0.5 * math.sin(elapsed * ff[5] + ff[4])
            if glow > 0.35:
                ix, iy = int(round(ff[0])), int(round(ff[1]))
                fch = "*" if glow > 0.78 else "."
                fcol = scale_rgb((255, 95, 75) if blood_moon else (205, 255, 95), glow)
                self._put(ch_buf, rgb_buf, ix, iy, fch, fcol)

        # U: Пасхалка НЛО над ночным лесом с зелёным лучом похищения!
        if 0.0 <= ufo_prog <= 1.0:
            # Летит слева -> зависает над лесом -> улетает вправо
            if ufo_prog < 0.30:
                u = ufo_prog / 0.30
                ux = int(self.cols * (0.04 + 0.22 * u))
                beam_on = False
            elif ufo_prog < 0.72:
                ux = int(self.cols * 0.26)
                beam_on = True
            else:
                u = (ufo_prog - 0.72) / 0.28
                ux = int(self.cols * (0.26 + 0.78 * u))
                beam_on = False

            uy = self.split_mid_y + 2 + int(round(math.sin(elapsed * 4.0) * 0.8))
            ufo_cx = ux + len(UFO_ART[0]) // 2

            # Луч похищения вниз в лес
            if beam_on:
                beam_top = uy + len(UFO_ART)
                beam_h = max(3, self.ground_y - beam_top)
                for dy in range(beam_h):
                    yy = beam_top + dy
                    half_w = 2 + int(dy * 0.45)
                    pulse = 0.65 + 0.35 * math.sin(elapsed * 12.0 - dy * 0.8)
                    for dx in range(-half_w, half_w + 1):
                        xx = ufo_cx + dx
                        if abs(dx) == half_w:
                            bch = "/" if dx < 0 else "\\"
                            bcol = scale_rgb((90, 255, 165), pulse)
                        elif (dx + dy + int(elapsed * 10)) % 3 == 0:
                            bch = "░"
                            bcol = scale_rgb((45, 235, 130), pulse * 0.75)
                        else:
                            bch = "·"
                            bcol = scale_rgb((35, 185, 105), pulse * 0.55)
                        self._put(ch_buf, rgb_buf, xx, yy, bch, bcol)

                # Поднимающийся вверх силуэт в луче
                abduct_y = self.ground_y - 1 - int(((ufo_prog - 0.30) / 0.42) * max(2, beam_h - 2))
                self._put(ch_buf, rgb_buf, ufo_cx, abduct_y, "o", (255, 255, 220))
                self._put(ch_buf, rgb_buf, ufo_cx, abduct_y + 1, "Y", (220, 255, 220))

            # Корпус летающей тарелки
            for r_i, line in enumerate(UFO_ART):
                yy = uy + r_i
                for c_i, ch in enumerate(line):
                    if ch == " ":
                        continue
                    xx = ux + c_i
                    if ch == "o":
                        lit = (c_i + int(elapsed * 8)) % 3 == 0
                        col = (85, 255, 155) if lit else (255, 75, 185)
                    elif ch == "=":
                        col = (120, 245, 255)
                    else:
                        col = (195, 212, 235)
                    self._put(ch_buf, rgb_buf, xx, yy, ch, col)


# ==============================================================================
# ОВЕРЛЕИ ПАСХАЛОК (F3, F5, F6, F8, F12, W, T, P)
# ==============================================================================
def draw_rat_webcam_overlay(ch_buf, rgb_buf, split_left, split_mid_y, bh_mask, elapsed, rem_sec):
    bw = min(split_left - 4, 40)
    bh = min(split_mid_y - 4, 15)
    if bw < 24 or bh < 11:
        return
    hx = max(1, (split_left - bw) // 2)
    hy = max(2, (split_mid_y - bh) // 2)

    for dy in range(bh):
        yy = hy + dy
        for dx in range(bw):
            xx = hx + dx
            if bh_mask[yy][xx]:
                continue
            if dy == 0:
                ch_buf[yy][xx] = "╔" if dx == 0 else ("╗" if dx == bw - 1 else "═")
                rgb_buf[yy][xx] = (245, 34, 44)
            elif dy == bh - 1:
                ch_buf[yy][xx] = "╚" if dx == 0 else ("╝" if dx == bw - 1 else "═")
                rgb_buf[yy][xx] = (245, 34, 44)
            elif dx == 0 or dx == bw - 1:
                ch_buf[yy][xx] = "║"
                rgb_buf[yy][xx] = (245, 34, 44)
            else:
                if random.random() < 0.08:
                    ch_buf[yy][xx] = random.choice((".", ":", "'"))
                    rgb_buf[yy][xx] = (28, 52, 34)
                else:
                    ch_buf[yy][xx] = " "
                    rgb_buf[yy][xx] = (0, 0, 0)

    rec_on = (int(elapsed * 3.0) % 2) == 0
    hdr = f" {'●' if rec_on else '○'} REC  CAM_01  {rem_sec:04.1f}s "
    for i, ch in enumerate(hdr[: bw - 4]):
        if not bh_mask[hy + 1][hx + 2 + i]:
            ch_buf[hy + 1][hx + 2 + i] = ch
            rgb_buf[hy + 1][hx + 2 + i] = (255, 48, 56) if i < 6 else (155, 245, 175)

    sy0 = hy + 2 + max(0, (bh - 5 - len(WEBCAM_SILHOUETTE)) // 2)
    for r_i, line in enumerate(WEBCAM_SILHOUETTE):
        yy = sy0 + r_i
        if yy >= hy + bh - 2:
            break
        sx0 = hx + max(2, (bw - len(line)) // 2)
        for c_i, ch in enumerate(line):
            xx = sx0 + c_i
            if hx + 1 <= xx < hx + bw - 1 and not bh_mask[yy][xx] and ch != " ":
                ch_buf[yy][xx] = ch
                if ch == "o":
                    rgb_buf[yy][xx] = (255, 45, 52)
                elif ch in "[]OBSERVING":
                    rgb_buf[yy][xx] = (255, 220, 95)
                else:
                    rgb_buf[yy][xx] = (72, 185, 110)

    foot = "[ FACE LOCKED // STREAMING ]"[: bw - 4]
    fx = hx + max(2, (bw - len(foot)) // 2)
    for i, ch in enumerate(foot):
        if not bh_mask[hy + bh - 2][fx + i]:
            ch_buf[hy + bh - 2][fx + i] = ch
            rgb_buf[hy + bh - 2][fx + i] = (255, 72, 78) if rec_on else (240, 220, 220)


def draw_rat_skull_overlay(ch_buf, rgb_buf, split_left, split_mid_y, bh_mask, elapsed, gx):
    sh = len(SKULL_ART)
    sw = max(len(l) for l in SKULL_ART)
    hx = max(1, (split_left - sw) // 2)
    hy = max(2, (split_mid_y - sh - 3) // 2)

    for yy in range(max(1, hy - 1), min(split_mid_y - 1, hy + sh + 3)):
        for xx in range(max(1, hx - 2), min(split_left - 1, hx + sw + 2)):
            if not bh_mask[yy][xx]:
                ch_buf[yy][xx] = " "
                rgb_buf[yy][xx] = (0, 0, 0)

    eye_shift = -1 if gx < -0.2 else (1 if gx > 0.2 else 0)
    pulse = 0.85 + 0.15 * math.sin(elapsed * 14.0)

    for r_i, line in enumerate(SKULL_ART):
        yy = hy + r_i
        if not (1 <= yy < split_mid_y - 1):
            continue
        for c_i, ch in enumerate(line):
            xx = hx + c_i
            if not (1 <= xx < split_left - 1) or bh_mask[yy][xx] or ch == " ":
                continue
            if ch == "@":
                ch_buf[yy][xx] = "█"
                rgb_buf[yy][xx] = (int(255 * pulse), 22, 28)
                px = xx + eye_shift
                if 1 <= px < split_left - 1 and not bh_mask[yy][px]:
                    ch_buf[yy][px] = "*"
                    rgb_buf[yy][px] = (255, 245, 195)
            elif ch in "$|":
                ch_buf[yy][xx] = ch
                rgb_buf[yy][xx] = (235, 228, 225)
            else:
                ch_buf[yy][xx] = ch
                rgb_buf[yy][xx] = (205, 42, 48) if (r_i in (5, 6)) else (225, 215, 212)

    cap = " [ ! ] НЕ ВЫКЛЮЧАЙ ПК [ ! ] "
    cy = min(split_mid_y - 2, hy + sh + 1)
    cx = max(1, (split_left - len(cap)) // 2)
    blink = (int(elapsed * 8) % 2) == 0
    for i, ch in enumerate(cap):
        xx = cx + i
        if 1 <= xx < split_left - 1 and not bh_mask[cy][xx]:
            ch_buf[cy][xx] = ch
            rgb_buf[cy][xx] = (255, 42, 48) if blink else (255, 242, 242)


def draw_rat_keylogger_overlay(ch_buf, rgb_buf, split_left, split_mid_y, bh_mask, elapsed, mx, my):
    bw = min(split_left - 4, 48)
    bh = min(split_mid_y - 4, 12)
    if bw < 26 or bh < 9:
        return
    hx = max(1, (split_left - bw) // 2)
    hy = max(2, (split_mid_y - bh) // 2)

    for dy in range(bh):
        yy = hy + dy
        for dx in range(bw):
            xx = hx + dx
            if bh_mask[yy][xx]:
                continue
            if dy in (0, bh - 1):
                ch_buf[yy][xx] = "═"
                rgb_buf[yy][xx] = (255, 165, 38)
            elif dx in (0, bw - 1):
                ch_buf[yy][xx] = "║"
                rgb_buf[yy][xx] = (255, 165, 38)
            else:
                ch_buf[yy][xx] = " "
                rgb_buf[yy][xx] = (0, 0, 0)

    hdr = " [KEYLOGGER // LIVE CAPTURE] "[: bw - 4]
    for i, ch in enumerate(hdr):
        if not bh_mask[hy + 1][hx + 2 + i]:
            ch_buf[hy + 1][hx + 2 + i] = ch
            rgb_buf[hy + 1][hx + 2 + i] = (255, 228, 120)

    shift = int(elapsed * 1.4)
    rows_avail = bh - 4
    for r_i in range(rows_avail):
        yy = hy + 2 + r_i
        if r_i == rows_avail - 1:
            txt = f"> [MOUSE] pos=({mx},{my}) [TRACKED]"
            col = (255, 88, 92)
        else:
            txt = FAKE_KEYLOG_LINES[(shift + r_i) % len(FAKE_KEYLOG_LINES)]
            col = (245, 200, 110) if (r_i % 2 == 0) else (195, 145, 75)
        for i, ch in enumerate(txt[: bw - 4]):
            if not bh_mask[yy][hx + 2 + i]:
                ch_buf[yy][hx + 2 + i] = ch
                rgb_buf[yy][hx + 2 + i] = col


def draw_cheatsheet_overlay(ch_buf, rgb_buf, cols, rows, now):
    """F12: Двухколоночная шпаргалка по всем 22 пасхалкам F1–F12 и Q–P."""
    left_items = [
        ("F1 ", "360 Total Security (очистка)", "CLN" if APP_STATE["mode"] == "clean" else "RDY"),
        ("F2 ", "Перезапустить ратку", "RAT" if APP_STATE["mode"] == "rat" else "IDL"),
        ("F3 ", "Взлом веб-камеры (8.5с)", "ON " if now < APP_STATE["webcam_until"] else "RDY"),
        ("F4 ", "Режим Ярости ратки", "ON " if APP_STATE["rage_mode"] else "OFF"),
        ("F5 ", "Фейк BSOD (Esc=выход)", "ON " if now < APP_STATE["bsod_until"] else "RDY"),
        ("F6 ", "Протокол «Череп» (5с)", "ON " if now < APP_STATE["skull_until"] else "RDY"),
        ("F7 ", "Красная Матрица ратки", "ON " if APP_STATE["matrix_mode"] else "OFF"),
        ("F8 ", "Окно кейлоггера (8.5с)", "ON " if now < APP_STATE["keylog_until"] else "RDY"),
        ("F9 ", "Квазар TON 618 (9с)", "ON " if now < APP_STATE["quasar_until"] else "RDY"),
        ("F10", "След. сезон яблони", "STP"),
        ("F11", "Кровавая луна в лесу", "ON " if APP_STATE["blood_moon"] else "OFF"),
        ("F12", "Эта шпаргалка", "ON "),
    ]
    right_items = [
        (" Q ", "Звук winsound (вкл/выкл)", "ON " if APP_STATE["sound_on"] else "OFF"),
        (" W ", "Метеоритный шторм везде", "ON " if APP_STATE["meteor_storm"] else "OFF"),
        (" E ", "Землетрясение экрана (4с)", "ON " if now < APP_STATE["quake_until"] else "RDY"),
        (" R ", "RGB-радуга всего экрана", "ON " if APP_STATE["rgb_mode"] else "OFF"),
        (" T ", "Матрица на весь экран (7с)", "ON " if now < APP_STATE["gmatrix_until"] else "RDY"),
        (" Y ", "Золотой урожай яблони", "ON " if APP_STATE["golden_tree"] else "OFF"),
        (" U ", "НЛО над ночным лесом (9с)", "ON " if now < APP_STATE["ufo_until"] else "RDY"),
        (" I ", "Негатив / инверсия цветов", "ON " if APP_STATE["invert_mode"] else "OFF"),
        (" O ", "Гипноз-спираль TON 618", "ON " if APP_STATE["hypno_bh"] else "OFF"),
        (" P ", "Пауза / Стоп-кадр", "ON " if APP_STATE["paused"] else "OFF"),
        ("ESC", "Закрыть BSOD досрочно", "---"),
        ("   ", "Раскладка RU/EN любая", "OK "),
    ]

    bw = min(cols - 2, 86)
    bh = 18
    hx = max(1, (cols - bw) // 2)
    hy = max(1, (rows - bh) // 2)
    mid_x = hx + bw // 2

    for dy in range(bh):
        yy = hy + dy
        if not (0 <= yy < rows):
            continue
        for dx in range(bw):
            xx = hx + dx
            if not (0 <= xx < cols):
                continue
            if dy == 0:
                ch_buf[yy][xx] = "╔" if dx == 0 else ("╗" if dx == bw - 1 else "═")
                rgb_buf[yy][xx] = (65, 228, 255)
            elif dy == bh - 1:
                ch_buf[yy][xx] = "╚" if dx == 0 else ("╝" if dx == bw - 1 else "═")
                rgb_buf[yy][xx] = (65, 228, 255)
            elif dx == 0 or dx == bw - 1:
                ch_buf[yy][xx] = "║"
                rgb_buf[yy][xx] = (65, 228, 255)
            else:
                ch_buf[yy][xx] = " "
                rgb_buf[yy][xx] = (0, 0, 0)

    title = " ПАСХАЛКИ: CTRL + ALT + SPACE + [F1..F12] или [Q..P] "[: bw - 4]
    tx = hx + max(2, (bw - len(title)) // 2)
    for i, ch in enumerate(title):
        ch_buf[hy + 1][tx + i] = ch
        rgb_buf[hy + 1][tx + i] = (255, 225, 95)

    for dx in range(1, bw - 1):
        ch_buf[hy + 2][hx + dx] = "─"
        rgb_buf[hy + 2][hx + dx] = (38, 120, 155)

    col_w = (bw - 5) // 2

    def draw_entry(base_x, yy, k, desc, st):
        if yy >= hy + bh - 2:
            return
        max_desc = max(8, col_w - 12)
        txt = f"[{k}] {desc[:max_desc]}"
        for i, ch in enumerate(txt):
            xx = base_x + i
            if xx < hx + bw - 2:
                ch_buf[yy][xx] = ch
                rgb_buf[yy][xx] = (110, 245, 255) if i < 5 else (215, 235, 245)
        st_txt = f"[{st}]"
        st_x = base_x + col_w - len(st_txt)
        st_col = (85, 250, 145) if st.strip() in ("ON", "CLN", "OK") else ((255, 195, 85) if st.strip() == "RAT" else (115, 140, 165))
        for i, ch in enumerate(st_txt):
            xx = st_x + i
            if 0 <= xx < hx + bw - 1:
                ch_buf[yy][xx] = ch
                rgb_buf[yy][xx] = st_col

    for idx in range(12):
        yy = hy + 3 + idx
        if yy >= hy + bh - 2:
            break
        ch_buf[yy][mid_x] = "│"
        rgb_buf[yy][mid_x] = (38, 120, 155)
        draw_entry(hx + 2, yy, *left_items[idx])
        draw_entry(mid_x + 2, yy, *right_items[idx])

    foot = " Нажми Ctrl+Alt+Space+F12 ещё раз, чтобы закрыть "[: bw - 4]
    fx = hx + max(2, (bw - len(foot)) // 2)
    for i, ch in enumerate(foot):
        ch_buf[hy + bh - 2][fx + i] = ch
        rgb_buf[hy + bh - 2][fx + i] = (125, 195, 220)


def render_bsod_screen(ch_buf, rgb_buf, cols, rows, now):
    pct = min(100, int(((now - APP_STATE["bsod_start"]) / 6.0) * 100))
    lx = max(4, int(cols * 0.12))
    ly = max(3, int(rows * 0.16))

    lines = [
        (":(", (255, 255, 255)),
        ("", (255, 255, 255)),
        ("На вашем ПК возникла проблема, и его необходимо перезагрузить.", (255, 255, 255)),
        ("Мы лишь собираем некоторые сведения об ошибке, а затем будет", (255, 255, 255)),
        ("выполнена автоматическая перезагрузка.", (255, 255, 255)),
        ("", (255, 255, 255)),
        (f"Выполнено: {pct}%", (255, 255, 255)),
        ("", (255, 255, 255)),
        ("██████████   Дополнительные сведения об этой проблеме:", (235, 245, 255)),
        ("█ ▄▄▄▄▄ █   https://www.windows.com/stopcode", (235, 245, 255)),
        ("█ █   █ █", (235, 245, 255)),
        ("█ █▄▄▄█ █   Код остановки: CRITICAL_RAT_INJECTION", (235, 245, 255)),
        ("█▄▄▄▄▄▄▄█   Что вызвало проблему: eye_monitor_v4.sys", (235, 245, 255)),
        ("", (235, 245, 255)),
        ("[PRANK MODE — закроется само или нажми ESC / Ctrl+Alt+Space+F5]", (175, 220, 255)),
    ]

    for idx, (txt, col) in enumerate(lines):
        yy = ly + idx
        if not (0 <= yy < rows):
            continue
        for i, ch in enumerate(txt):
            xx = lx + i
            if 0 <= xx < cols:
                ch_buf[yy][xx] = ch
                rgb_buf[yy][xx] = col


def draw_zone_dividers(ch_buf, rgb_buf, cols, rows, split_left, split_right, split_mid_y, bh_mask):
    div_col = (34, 34, 44)
    if 0 <= split_mid_y < rows:
        for x in range(0, split_left):
            if not bh_mask[split_mid_y][x] and ch_buf[split_mid_y][x] == " ":
                ch_buf[split_mid_y][x] = "─"
                rgb_buf[split_mid_y][x] = div_col
        for x in range(split_right, cols):
            if not bh_mask[split_mid_y][x] and ch_buf[split_mid_y][x] == " ":
                ch_buf[split_mid_y][x] = "─"
                rgb_buf[split_mid_y][x] = div_col

    for y in range(0, split_mid_y):
        if 0 <= split_left < cols and not bh_mask[y][split_left] and ch_buf[y][split_left] == " ":
            ch_buf[y][split_left] = "│"
            rgb_buf[y][split_left] = div_col
        if 0 <= split_right < cols and not bh_mask[y][split_right] and ch_buf[y][split_right] == " ":
            ch_buf[y][split_right] = "│"
            rgb_buf[y][split_right] = div_col


def main():
    hide_console_if_present()
    kill_previous_instance()

    sw = max(800, user32.GetSystemMetrics(0))
    sh = max(600, user32.GetSystemMetrics(1))

    hwnd, attached, insert_after = create_wallpaper_window(sw, sh)
    av_hwnd = create_antivirus_window(sw, sh)
    APP_STATE["av_hwnd"] = av_hwnd

    hdc = user32.GetDC(hwnd)
    mem_dc = gdi32.CreateCompatibleDC(hdc)
    mem_bmp = gdi32.CreateCompatibleBitmap(hdc, sw, sh)
    old_bmp = gdi32.SelectObject(mem_dc, mem_bmp)

    font_px = max(15, min(20, sh // 58))
    h_font = gdi32.CreateFontW(
        -font_px, 0, 0, 0, 400, 0, 0, 0, 1, 0, 0, 5, 49, "Consolas"
    )
    old_font = gdi32.SelectObject(mem_dc, h_font)
    gdi32.SetBkMode(mem_dc, TRANSPARENT)

    tm = TEXTMETRICW()
    gdi32.GetTextMetricsW(mem_dc, ctypes.byref(tm))
    cell_w = max(6, int(tm.tmAveCharWidth))
    cell_h = max(12, int(tm.tmHeight))
    cols = max(80, (sw + cell_w - 1) // cell_w)
    rows = max(28, (sh + cell_h - 1) // cell_h)
    aspect = cell_h / float(cell_w)

    black_brush = gdi32.CreateSolidBrush(0x000000)
    bsod_brush = gdi32.CreateSolidBrush(rgb_color(0, 118, 214))
    full_rc = RECT(0, 0, sw, sh)

    # Разметка всех 5 зон
    split_left = int(cols * 0.33)
    split_right = int(cols * 0.68)
    split_mid_y = int(rows * 0.51)

    bh_cx = cols * 0.50
    bh_cy = rows * 0.54
    bh_zone_rx = cols * 0.24
    bh_zone_ry = rows * 0.20
    bh_data = precompute_ton618(cols, rows, aspect, bh_cx, bh_cy, bh_zone_rx, bh_zone_ry)
    bh_mask = bh_data["zone_mask"]
    bh_px_x = bh_cx * cell_w
    bh_px_y = bh_cy * cell_h

    def is_in_bh(x, y):
        return 0 <= y < rows and 0 <= x < cols and bh_mask[y][x]

    apple_tree_zone = AppleTreeZone(
        split_left + 1, split_right, split_mid_y, bh_mask, bh_cy, bh_zone_ry, rows
    )
    hud_zone = CyberHudZone(split_right + 1, cols, split_mid_y, bh_mask)
    night_forest_zone = NightForestZone(cols, rows, aspect, split_mid_y, bh_mask)

    rat_cx = split_left * 0.46
    rat_cy = split_mid_y * 0.50
    rat_eye_rx = max(14.0, min(split_left * 0.39, split_mid_y * 1.38))
    rat_eye_ry = max(5.5, min(split_mid_y * 0.33, (rat_eye_rx * 0.56) / aspect))
    rat_sphere_r = rat_eye_rx * 0.86

    rat_px_x = rat_cx * cell_w
    rat_px_y = rat_cy * cell_h
    virtual_z = max(200.0, min(sw, sh) * 0.44)
    pupil_px_radius = max(40.0, min(sw, sh) * 0.12)

    matrix_drops = [
        [x, random.uniform(-split_mid_y, split_mid_y), random.uniform(0.32, 0.72), random.randint(4, 9)]
        for x in range(1, split_left - 1, 2)
    ]
    global_matrix_drops = [
        [x, random.uniform(-rows, rows), random.uniform(0.45, 1.05), random.randint(6, 13)]
        for x in range(0, cols, 2)
    ]
    global_meteors = [
        [random.uniform(0, cols), random.uniform(-rows * 0.5, rows), random.uniform(1.6, 2.8), random.uniform(0.55, 1.05), random.choice(((255, 225, 135), (145, 228, 255), (255, 145, 220)))]
        for _ in range(18)
    ]
    matrix_glyphs = "0123456789ABCDEF#@$%&*<>?/"

    start_time = time.time()
    last_frame_now = start_time
    sim_elapsed = 0.0
    APP_STATE["rat_sim_t"] = 0.0
    cycle_len = 38.0

    smooth_gx = 0.0
    smooth_gy = 0.0
    smooth_hover = 0.0
    smooth_bh_boost = 0.0

    hack_pct = 0
    hack_logs = list(FAKE_FILES[:6])
    hack_active_prev = False

    bone_drips = []
    blink_until = 0.0
    next_blink_at = 4.5
    last_z_check = 0.0

    prev_f_keys = [False] * 12
    prev_qp_keys = [False] * len(QP_KEYS)

    msg = wintypes.MSG()
    running = True

    try:
        while running:
            t0 = time.perf_counter()

            while user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, PM_REMOVE):
                if msg.message == WM_QUIT:
                    running = False
                    break
                user32.TranslateMessage(ctypes.byref(msg))
                user32.DispatchMessageW(ctypes.byref(msg))
            if not running:
                break

            now = time.time()
            real_elapsed = now - start_time
            dt_real = max(0.0, min(0.20, now - last_frame_now))
            last_frame_now = now

            if not APP_STATE["paused"]:
                sim_elapsed += dt_real

            elapsed = sim_elapsed

            if now < APP_STATE["bsod_until"] and is_key_down(VK_ESCAPE):
                APP_STATE["bsod_until"] = 0.0
                play_sfx(SFX_OFF)

            # Обработка горячих клавиш Ctrl + Alt + Space + F1..F12
            mod_down = is_key_down(VK_CONTROL) and is_key_down(VK_MENU) and is_key_down(VK_SPACE)
            for idx in range(12):
                is_down = mod_down and is_key_down(VK_F1 + idx)
                if is_down and not prev_f_keys[idx]:
                    f_num = idx + 1
                    if f_num == 1:
                        APP_STATE["bsod_until"] = 0.0
                        open_antivirus_window()
                        play_sfx(SFX_ON)
                    elif f_num == 2:
                        if av_hwnd:
                            user32.ShowWindow(av_hwnd, SW_HIDE)
                        APP_STATE["mode"] = "rat"
                        APP_STATE["rat_sim_t"] = 0.0
                        APP_STATE["bsod_until"] = 0.0
                        hack_pct = 0
                        hack_active_prev = False
                        bone_drips.clear()
                        play_sfx(SFX_ALARM)
                    elif f_num == 3:
                        turning_on = now >= APP_STATE["webcam_until"]
                        APP_STATE["webcam_until"] = (now + 8.5) if turning_on else 0.0
                        APP_STATE["skull_until"] = 0.0
                        APP_STATE["keylog_until"] = 0.0
                        play_sfx(SFX_ALARM if turning_on else SFX_OFF)
                    elif f_num == 4:
                        APP_STATE["rage_mode"] = not APP_STATE["rage_mode"]
                        if APP_STATE["rage_mode"]:
                            APP_STATE["mode"] = "rat"
                        play_sfx(SFX_ALARM if APP_STATE["rage_mode"] else SFX_OFF)
                    elif f_num == 5:
                        if now < APP_STATE["bsod_until"]:
                            APP_STATE["bsod_until"] = 0.0
                            play_sfx(SFX_OFF)
                        else:
                            APP_STATE["bsod_start"] = now
                            APP_STATE["bsod_until"] = now + 6.5
                            play_sfx(SFX_BSOD)
                    elif f_num == 6:
                        turning_on = now >= APP_STATE["skull_until"]
                        APP_STATE["skull_until"] = (now + 5.2) if turning_on else 0.0
                        APP_STATE["webcam_until"] = 0.0
                        APP_STATE["keylog_until"] = 0.0
                        play_sfx(SFX_SKULL if turning_on else SFX_OFF)
                    elif f_num == 7:
                        APP_STATE["matrix_mode"] = not APP_STATE["matrix_mode"]
                        play_sfx(SFX_ON if APP_STATE["matrix_mode"] else SFX_OFF)
                    elif f_num == 8:
                        turning_on = now >= APP_STATE["keylog_until"]
                        APP_STATE["keylog_until"] = (now + 8.5) if turning_on else 0.0
                        APP_STATE["webcam_until"] = 0.0
                        APP_STATE["skull_until"] = 0.0
                        play_sfx(SFX_ALARM if turning_on else SFX_OFF)
                    elif f_num == 9:
                        turning_on = now >= APP_STATE["quasar_until"]
                        APP_STATE["quasar_until"] = (now + 9.0) if turning_on else 0.0
                        play_sfx(SFX_QUASAR if turning_on else SFX_OFF)
                    elif f_num == 10:
                        apple_tree_zone.skip_to_next_season(elapsed)
                        play_sfx(SFX_STEP)
                    elif f_num == 11:
                        APP_STATE["blood_moon"] = not APP_STATE["blood_moon"]
                        play_sfx(SFX_SKULL if APP_STATE["blood_moon"] else SFX_OFF)
                    elif f_num == 12:
                        APP_STATE["show_help"] = not APP_STATE["show_help"]
                        play_sfx(SFX_ON if APP_STATE["show_help"] else SFX_OFF)
                prev_f_keys[idx] = is_down

            # Обработка новых пасхалок Ctrl + Alt + Space + Q..P
            for idx, (k_name, vk_code) in enumerate(QP_KEYS):
                is_down = mod_down and is_key_down(vk_code)
                if is_down and not prev_qp_keys[idx]:
                    if k_name == "Q":
                        APP_STATE["sound_on"] = not APP_STATE["sound_on"]
                        if APP_STATE["sound_on"]:
                            play_sfx(SFX_ON, force=True)
                    elif k_name == "W":
                        APP_STATE["meteor_storm"] = not APP_STATE["meteor_storm"]
                        play_sfx(SFX_QUASAR if APP_STATE["meteor_storm"] else SFX_OFF)
                    elif k_name == "E":
                        APP_STATE["quake_until"] = 0.0 if now < APP_STATE["quake_until"] else (now + 4.0)
                        play_sfx(SFX_QUAKE if now < APP_STATE["quake_until"] else SFX_OFF)
                    elif k_name == "R":
                        APP_STATE["rgb_mode"] = not APP_STATE["rgb_mode"]
                        play_sfx(SFX_ON if APP_STATE["rgb_mode"] else SFX_OFF)
                    elif k_name == "T":
                        turning_on = now >= APP_STATE["gmatrix_until"]
                        APP_STATE["gmatrix_until"] = (now + 7.0) if turning_on else 0.0
                        play_sfx(SFX_ON if turning_on else SFX_OFF)
                    elif k_name == "Y":
                        APP_STATE["golden_tree"] = not APP_STATE["golden_tree"]
                        play_sfx(SFX_CLEAN if APP_STATE["golden_tree"] else SFX_OFF)
                    elif k_name == "U":
                        if now < APP_STATE["ufo_until"]:
                            APP_STATE["ufo_until"] = 0.0
                            play_sfx(SFX_OFF)
                        else:
                            APP_STATE["ufo_start"] = now
                            APP_STATE["ufo_until"] = now + 9.0
                            play_sfx(SFX_UFO)
                    elif k_name == "I":
                        APP_STATE["invert_mode"] = not APP_STATE["invert_mode"]
                        play_sfx(SFX_STEP)
                    elif k_name == "O":
                        APP_STATE["hypno_bh"] = not APP_STATE["hypno_bh"]
                        play_sfx(SFX_QUASAR if APP_STATE["hypno_bh"] else SFX_OFF)
                    elif k_name == "P":
                        APP_STATE["paused"] = not APP_STATE["paused"]
                        play_sfx(SFX_PAUSE if APP_STATE["paused"] else SFX_ON)
                prev_qp_keys[idx] = is_down

            # Логика очистки 360 Total Security
            if APP_STATE["av_phase"] == "cleaning":
                clean_p = min(100, int(((now - APP_STATE["av_clean_start"]) / 2.2) * 100))
                if clean_p != APP_STATE["av_progress"]:
                    APP_STATE["av_progress"] = clean_p
                    if av_hwnd:
                        user32.InvalidateRect(av_hwnd, None, False)
                if clean_p >= 100:
                    APP_STATE["av_phase"] = "done"
                    APP_STATE["av_done_at"] = now
                    APP_STATE["mode"] = "clean"
                    APP_STATE["rage_mode"] = False
                    APP_STATE["webcam_until"] = 0.0
                    APP_STATE["skull_until"] = 0.0
                    APP_STATE["keylog_until"] = 0.0
                    bone_drips.clear()
                    play_sfx(SFX_CLEAN)
                    if av_hwnd:
                        user32.InvalidateRect(av_hwnd, None, False)
            elif APP_STATE["av_phase"] == "done":
                if (now - APP_STATE["av_done_at"]) >= 2.2 and av_hwnd and user32.IsWindowVisible(av_hwnd):
                    user32.ShowWindow(av_hwnd, SW_HIDE)

            if now - last_z_check > 2.0:
                if attached and insert_after:
                    user32.SetWindowPos(
                        hwnd, insert_after, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE
                    )
                elif not attached:
                    user32.SetWindowPos(
                        hwnd, HWND_BOTTOM, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE
                    )
                last_z_check = now

            ch_buf = [[" "] * cols for _ in range(rows)]
            rgb_buf = [[(0, 0, 0)] * cols for _ in range(rows)]

            bsod_active = now < APP_STATE["bsod_until"]
            if bsod_active:
                render_bsod_screen(ch_buf, rgb_buf, cols, rows, now)
                user32.FillRect(mem_dc, ctypes.byref(full_rc), bsod_brush)
            else:
                paused = APP_STATE["paused"]
                is_clean = APP_STATE["mode"] == "clean"
                rage = APP_STATE["rage_mode"] and (not is_clean)
                rat_speed = 1.65 if rage else 1.0
                if not paused:
                    APP_STATE["rat_sim_t"] += dt_real * rat_speed
                rat_elapsed = APP_STATE["rat_sim_t"]
                cycle_t = rat_elapsed % cycle_len

                webcam_active = now < APP_STATE["webcam_until"]
                skull_active = now < APP_STATE["skull_until"]
                keylog_active = now < APP_STATE["keylog_until"]
                special_rat_ov = webcam_active or skull_active or keylog_active

                if not is_clean:
                    show_szadi = (3.5 <= cycle_t < 5.1) or (13.5 <= cycle_t < 15.0)
                    show_see_you = (9.2 <= cycle_t < 11.0)
                    show_hack_box = (5.4 <= cycle_t <= 8.8) or (15.4 <= cycle_t <= 19.6)
                    show_found_text = 20.0 <= cycle_t < 23.0
                    show_turn_text = 23.0 <= cycle_t < 26.0
                    show_ransom_box = cycle_t >= 26.2

                    szadi_hits = sum(1 for st in (3.5, 9.2, 13.5) if cycle_t >= st)
                    blood_progress = 1.0 if rage else min(1.0, (cycle_t / 19.5) * 0.65 + (szadi_hits / 3.0) * 0.35)

                    if show_hack_box and not paused:
                        if not hack_active_prev:
                            hack_pct = 0
                            hack_logs = random.sample(FAKE_FILES, 6)
                        hack_pct = min(100, hack_pct + random.randint(2, 5))
                        if random.random() < 0.35:
                            hack_logs.pop(0)
                            hack_logs.append(random.choice(FAKE_FILES))
                    hack_active_prev = show_hack_box

                    if not paused:
                        if random.random() < (0.55 if rage else 0.32):
                            bone_drips.append([random.randint(0, 4), 0.0, random.uniform(0.30, 0.65)])
                        new_drips = []
                        for dcol, dy, dspd in bone_drips:
                            dy += dspd
                            if dy < 9.0:
                                new_drips.append([dcol, dy, dspd])
                        bone_drips = new_drips
                else:
                    show_szadi = False
                    show_see_you = False
                    show_hack_box = False
                    show_found_text = False
                    show_turn_text = False
                    show_ransom_box = False
                    blood_progress = 0.0

                if not paused and elapsed >= next_blink_at and not show_ransom_box and not rage:
                    blink_until = elapsed + 0.16
                    next_blink_at = elapsed + random.uniform(3.8, 7.5)
                if elapsed < blink_until:
                    bp = abs((elapsed - (blink_until - 0.16)) / 0.08 - 1.0)
                    blink_open = 0.10 + 0.90 * bp
                else:
                    blink_open = 1.0

                mx, my = get_cursor_pos()
                cursor_col = mx / float(cell_w)
                cursor_row = my / float(cell_h)

                if not paused:
                    dx_px = mx - rat_px_x
                    dy_px = my - rat_px_y
                    inv_len = 1.0 / math.sqrt(dx_px * dx_px + dy_px * dy_px + virtual_z * virtual_z)
                    target_gx = dx_px * inv_len
                    target_gy = dy_px * inv_len
                    if rage:
                        target_gx += random.uniform(-0.07, 0.07)
                        target_gy += random.uniform(-0.05, 0.05)

                    g_mag = math.hypot(target_gx, target_gy)
                    max_g = 0.62
                    if g_mag > max_g:
                        s = max_g / g_mag
                        target_gx *= s
                        target_gy *= s

                    smooth_gx += (target_gx - smooth_gx) * 0.35
                    smooth_gy += (target_gy - smooth_gy) * 0.35

                    dist_to_eye = math.hypot(dx_px, dy_px)
                    target_hover = max(0.0, 1.0 - min(1.0, dist_to_eye / pupil_px_radius))
                    smooth_hover += (target_hover - smooth_hover) * 0.28

                    dist_to_bh = math.hypot(mx - bh_px_x, my - bh_px_y)
                    target_bh_boost = max(0.0, 1.0 - min(1.0, dist_to_bh / max(130.0, min(sw, sh) * 0.34)))
                    smooth_bh_boost += (target_bh_boost - smooth_bh_boost) * 0.15

                gx = smooth_gx
                gy = smooth_gy
                gz = math.sqrt(max(0.15, 1.0 - gx * gx - gy * gy))

                r_len = math.hypot(gz, gx)
                rx_v = gz / r_len
                rz_v = -gx / r_len
                ux_v = -gy * gx / r_len
                uy_v = r_len
                uz_v = -gy * gz / r_len

                if is_clean:
                    pupil_rx = 0.155 * (1.0 - 0.22 * smooth_hover)
                    pupil_ry = 0.155 * (1.0 - 0.22 * smooth_hover)
                elif rage:
                    pupil_rx = 0.036
                    pupil_ry = 0.235
                else:
                    cat_wave = math.sin(elapsed * 1.9) * math.cos(elapsed * 0.85)
                    cat_auto = max(0.0, min(1.0, (cat_wave - 0.42) / 0.58))
                    cat_f = max(cat_auto, smooth_hover * 0.92)
                    pupil_rx = 0.16 * (1.0 - 0.78 * cat_f)
                    pupil_ry = 0.17 + 0.055 * cat_f

                iris_r = 0.40

                # ==========================================================
                # ЗОНА 1 (ЛЕВЫЙ ВЕРХ): РАТКА
                # ==========================================================
                if APP_STATE["matrix_mode"]:
                    for md in matrix_drops:
                        if not paused:
                            md[1] += md[2] * (1.5 if rage else 1.0)
                            if md[1] - md[3] >= split_mid_y:
                                md[1] = random.uniform(-4.0, 1.0)
                                md[2] = random.uniform(0.32, 0.72)
                        head_y = int(md[1])
                        col_x = md[0]
                        for t_i in range(md[3]):
                            yy = head_y - t_i
                            if 1 <= yy < split_mid_y - 1 and not bh_mask[yy][col_x]:
                                ch_buf[yy][col_x] = matrix_glyphs[(col_x * 7 + yy * 13 + int(elapsed * 12)) % len(matrix_glyphs)]
                                if t_i == 0:
                                    rgb_buf[yy][col_x] = (255, 225, 225) if not is_clean else (210, 255, 235)
                                else:
                                    fade = max(0.15, 1.0 - t_i / float(md[3]))
                                    base_mc = (65, 235, 165) if is_clean else (225, 22, 34)
                                    rgb_buf[yy][col_x] = scale_rgb(base_mc, fade)
                else:
                    bg_shift = int(elapsed * (6 if is_clean else (18 if rage else 10)))
                    for y in range(1, split_mid_y - 1):
                        row_ch = ch_buf[y]
                        row_rgb = rgb_buf[y]
                        for x in range(0, split_left, 2):
                            if bh_mask[y][x]:
                                continue
                            h_val = (x * 17 + (y + bg_shift) * 3) % 29
                            if h_val < 2:
                                row_ch[x] = "|" if h_val == 0 else ":"
                                if is_clean:
                                    row_rgb[x] = (14, 34, 62) if (x % 4 == 0) else (8, 20, 38)
                                else:
                                    row_rgb[x] = (88, 8, 14) if rage else ((48, 4, 8) if (x % 4 == 0) else (28, 2, 4))

                y_min = max(1, int(rat_cy - rat_eye_ry * 1.38))
                y_max = min(split_mid_y - 2, int(rat_cy + rat_eye_ry * 1.42))
                x_min = max(0, int(rat_cx - rat_eye_rx * 1.04))
                x_max = min(split_left - 1, int(rat_cx + rat_eye_rx * 1.04))
                dim_eye = 0.35 if show_ransom_box else 1.0

                glitch_row_y = random.randint(y_min, y_max) if (not paused and not is_clean and random.random() < (0.35 if rage else 0.08)) else -99
                glitch_row_dx = random.choice((-2, -1, 1, 2)) if glitch_row_y != -99 else 0

                for y in range(y_min, y_max + 1):
                    v = (y - rat_cy) / rat_eye_ry
                    sy = ((y - rat_cy) * aspect) / rat_sphere_r
                    row_ch = ch_buf[y]
                    row_rgb = rgb_buf[y]
                    rdx = glitch_row_dx if y == glitch_row_y else 0

                    for x in range(x_min, x_max + 1):
                        dst_x = x + rdx
                        if not (0 <= dst_x < split_left) or bh_mask[y][dst_x]:
                            continue
                        u = (x - rat_cx) / rat_eye_rx
                        au = abs(u)
                        if au >= 1.0:
                            continue

                        lid = ((1.0 - u * u) ** 0.88) * blink_open
                        av = abs(v)

                        if av > lid:
                            if is_clean:
                                if av <= lid + 0.14 and au < 0.98:
                                    row_ch[dst_x] = "k" if ((x + y) % 2 == 0) else "c"
                                    row_rgb[dst_x] = (125, 145, 170)
                                elif v < 0 and au < 0.84 and (lid + 0.20 <= av <= lid + 0.27):
                                    row_ch[dst_x] = "c" if (x % 2 == 0) else ":"
                                    row_rgb[dst_x] = (65, 82, 104)
                                elif v > 0 and au < 0.78 and av <= lid + 0.32:
                                    if math.sin(x * 0.65) > 0.28:
                                        row_ch[dst_x] = "|" if (av < lid + 0.23) else "k"
                                        row_rgb[dst_x] = (88, 106, 130)
                            else:
                                lid_boost = 1.35 if rage else 1.0
                                if av <= lid + 0.14 and au < 0.98:
                                    row_ch[dst_x] = "k" if ((x + y) % 2 == 0) else "c"
                                    row_rgb[dst_x] = (min(255, int(165 * dim_eye * lid_boost)), int(12 * dim_eye), int(16 * dim_eye))
                                elif v < 0 and au < 0.84 and (lid + 0.20 <= av <= lid + 0.27):
                                    row_ch[dst_x] = "c" if (x % 2 == 0) else ":"
                                    row_rgb[dst_x] = (min(255, int(95 * dim_eye * lid_boost)), int(8 * dim_eye), int(10 * dim_eye))
                                elif v > 0 and au < 0.78 and av <= lid + 0.35:
                                    if math.sin(x * 0.65) > 0.18:
                                        row_ch[dst_x] = "|" if (av < lid + 0.26) else "k"
                                        row_rgb[dst_x] = (min(255, int(135 * dim_eye * lid_boost)), int(8 * dim_eye), int(12 * dim_eye))
                            continue

                        sx = (x - rat_cx) / rat_sphere_r
                        r2 = sx * sx + sy * sy
                        sz = math.sqrt(max(0.01, 1.0 - min(0.99, r2)))

                        lid_dist = lid - av
                        lid_shadow = min(1.0, lid_dist / 0.26)
                        top_shadow = 0.72 if v < -lid * 0.52 else 1.0

                        lx = sx * rx_v + sz * rz_v
                        ly = sx * ux_v + sy * uy_v + sz * uz_v
                        dot_g = sx * gx + sy * gy + sz * gz

                        p_d2 = (lx / pupil_rx) ** 2 + (ly / pupil_ry) ** 2
                        i_dist = math.hypot(lx, ly)

                        glint1 = ((lx + 0.095) ** 2 + (ly + 0.095) ** 2) < 0.0032
                        glint2 = ((lx - 0.11) ** 2 + (ly - 0.09) ** 2) < 0.0012

                        in_blood = False
                        blood_tip = False
                        if (not is_clean) and (not show_ransom_box) and blood_progress > 0.03:
                            fall_ratio = (v + lid) / max(0.05, 2.0 * lid)
                            for b_u, b_spd, b_w, b_ph in BLOOD_STREAMS:
                                stream_x = rat_cx + b_u * rat_eye_rx + math.sin(y * 0.55 + b_ph) * 0.8
                                max_fall = min(0.92, blood_progress * b_spd * 1.05)
                                if abs(x - stream_x) <= b_w and 0.0 <= fall_ratio <= max_fall:
                                    in_blood = True
                                    if fall_ratio > max_fall - 0.14:
                                        blood_tip = True
                                    break

                        if glint1 and not in_blood and dot_g > 0.0:
                            row_ch[dst_x] = "@"
                            row_rgb[dst_x] = (int(255 * dim_eye), int(255 * dim_eye), int(255 * dim_eye))
                        elif dot_g > 0.0 and p_d2 <= 1.0:
                            row_ch[dst_x] = " "
                            row_rgb[dst_x] = (0, 0, 0)
                        elif in_blood:
                            if blood_tip:
                                row_ch[dst_x] = random.choice(["#", "8", "B", "v"])
                                row_rgb[dst_x] = (248, 22, 28)
                            else:
                                row_ch[dst_x] = ASCII_RAMP[int((0.46 + 0.46 * sz) * RAMP_LEN)]
                                row_rgb[dst_x] = (200, 10, 16) if ((x + y) % 2 == 0) else (152, 4, 10)
                        elif dot_g > 0.0 and i_dist <= iris_r:
                            if glint2:
                                row_ch[dst_x] = "o"
                                row_rgb[dst_x] = (int(235 * dim_eye), int(245 * dim_eye), int(255 * dim_eye))
                            else:
                                ang = math.atan2(ly, lx)
                                fiber1 = 0.5 + 0.5 * math.sin(ang * 24.0 + math.sin(i_dist * 22.0) * 1.3)
                                fiber2 = 0.5 + 0.5 * math.sin(ang * 11.0 - i_dist * 16.0)
                                fiber = 0.65 * fiber1 + 0.35 * fiber2
                                collarette = 1.0 if abs(i_dist - 0.23) < 0.038 else 0.0

                                if is_clean:
                                    if i_dist > iris_r * 0.85:
                                        lum = 0.26 + 0.34 * fiber
                                        row_ch[dst_x] = ASCII_RAMP[int(lum * RAMP_LEN)]
                                        row_rgb[dst_x] = (16, 56, 138)
                                    else:
                                        lum = min(0.99, (0.40 + 0.55 * fiber + 0.15 * collarette) * lid_shadow)
                                        row_ch[dst_x] = ASCII_RAMP[max(1, min(RAMP_LEN, int(lum * RAMP_LEN)))]
                                        r_c = int(min(255, (18 + 70 * fiber * fiber + 55 * collarette) * lid_shadow))
                                        g_c = int(min(255, (115 + 95 * fiber + 40 * collarette) * lid_shadow))
                                        b_c = int(min(255, (205 + 50 * fiber + 25 * collarette) * lid_shadow))
                                        row_rgb[dst_x] = (r_c, g_c, b_c)
                                elif rage:
                                    lum = min(0.99, (0.46 + 0.54 * fiber + 0.20 * collarette) * lid_shadow)
                                    row_ch[dst_x] = ASCII_RAMP[max(1, min(RAMP_LEN, int(lum * RAMP_LEN)))]
                                    r_c = 255
                                    g_c = int(min(220, (35 + 150 * fiber * fiber + 65 * collarette) * lid_shadow))
                                    b_c = int(min(80, (10 + 35 * collarette) * lid_shadow))
                                    row_rgb[dst_x] = (r_c, g_c, b_c)
                                else:
                                    if i_dist > iris_r * 0.85:
                                        lum = 0.24 + 0.34 * fiber
                                        row_ch[dst_x] = ASCII_RAMP[int(lum * RAMP_LEN)]
                                        row_rgb[dst_x] = (int(148 * dim_eye), int(10 * dim_eye), int(14 * dim_eye))
                                    else:
                                        lum = min(0.99, (0.38 + 0.56 * fiber + 0.16 * collarette) * lid_shadow)
                                        row_ch[dst_x] = ASCII_RAMP[max(1, min(RAMP_LEN, int(lum * RAMP_LEN)))]
                                        r_c = int(min(255, (190 + 65 * fiber + 25 * collarette) * lid_shadow) * dim_eye)
                                        g_c = int(min(255, (20 + 100 * fiber * fiber + 45 * collarette) * lid_shadow) * dim_eye)
                                        b_c = int(min(255, (24 + 88 * fiber * fiber + 35 * collarette) * lid_shadow) * dim_eye)
                                        row_rgb[dst_x] = (r_c, g_c, b_c)
                        else:
                            lum = (0.30 + 0.70 * sz) * (0.44 + 0.56 * lid_shadow) * top_shadow
                            lum = max(0.08, min(0.99, lum))
                            row_ch[dst_x] = ASCII_RAMP[int(lum * RAMP_LEN)]

                            if is_clean:
                                row_rgb[dst_x] = (int(238 * lum), int(244 * lum), int(252 * lum))
                            elif rage:
                                row_rgb[dst_x] = (int(165 * lum), int(16 * lum), int(18 * lum))
                            else:
                                is_tear_duct = u < -0.78
                                vein_wave = math.sin(v * 13.0 + math.sin(u * 8.0) * 1.8)
                                is_vein = (au > 0.54) and (abs(vein_wave) > 0.94)

                                if is_tear_duct:
                                    row_rgb[dst_x] = (int(175 * lum * dim_eye), int(24 * lum * dim_eye), int(28 * lum * dim_eye))
                                elif is_vein:
                                    row_rgb[dst_x] = (int(215 * lum * dim_eye), int(28 * lum * dim_eye), int(34 * lum * dim_eye))
                                else:
                                    white_mix = max(0.0, min(1.0, (lid_shadow - 0.14) * (1.0 - au * 0.52) * 1.38))
                                    r_c = int((142 + 113 * lum) * dim_eye)
                                    gb_c = int((18 + 235 * (white_mix ** 1.2) * lum) * dim_eye)
                                    row_rgb[dst_x] = (r_c, gb_c, gb_c)

                if not is_clean and not special_rat_ov:
                    bone_h = len(MINI_BONE_ART)
                    bone_w = max(len(line) for line in MINI_BONE_ART)
                    bx = max(1, split_left - bone_w - 1)
                    by = 2

                    for r_i, line in enumerate(MINI_BONE_ART):
                        yy = by + r_i
                        if 0 <= yy < split_mid_y - 1:
                            for c_i, ch in enumerate(line):
                                xx = bx + c_i
                                if 0 <= xx < split_left and not bh_mask[yy][xx] and ch != " ":
                                    ch_buf[yy][xx] = ch
                                    if ch in "#%@M+:":
                                        rgb_buf[yy][xx] = (205, 18, 26) if ch in "#%M" else (145, 8, 14)
                                    else:
                                        rgb_buf[yy][xx] = (232, 228, 220)

                    drip_y0 = by + bone_h - 1
                    for dcol, dy, _ in bone_drips:
                        xx = bx + bone_w - 1 - dcol
                        yy = int(drip_y0 + dy)
                        if 0 <= xx < split_left and 0 <= yy < split_mid_y - 1 and not bh_mask[yy][xx]:
                            ch_buf[yy][xx] = "|" if dy < 6 else "."
                            rgb_buf[yy][xx] = (225, 15, 22)

                rec_blink = (int(elapsed * (5 if rage else 2.5)) % 2) == 0
                if is_clean:
                    top_status = " ● 360 SHIELD: ACTIVE  |  0 THREATS "
                    top_col = (85, 235, 175)
                else:
                    mode_tag = "OVERDRIVE" if rage else "RAT_v4.9"
                    top_status = f" {'●' if rec_blink else '○'} REC | {mode_tag} | CAM:ON | MIC:ON "
                    top_col = (255, 52, 62) if rec_blink else (195, 55, 65)
                for i, ch in enumerate(top_status[: split_left - 2]):
                    xx = 1 + i
                    if not bh_mask[0][xx]:
                        ch_buf[0][xx] = ch
                        rgb_buf[0][xx] = top_col if i < 6 else ((145, 235, 210) if is_clean else (225, 155, 160))

                if is_clean:
                    ticker_txt = " > [360] monitoring_clean // F2=RAT  F12=HELP"
                    ticker_col = (72, 165, 195)
                else:
                    t_idx = int(elapsed / 2.6) % (len(SPY_TICKER_LINES) + 1)
                    if t_idx == len(SPY_TICKER_LINES):
                        ticker_txt = f" > [CUR] target_mouse: ({mx},{my}) LOCKED"
                    else:
                        ticker_txt = " " + SPY_TICKER_LINES[t_idx]
                    ticker_col = (225, 68, 76) if rage else (175, 48, 56)
                ty = split_mid_y - 1
                for i, ch in enumerate(ticker_txt[: split_left - 2]):
                    xx = 1 + i
                    if 0 <= ty < rows and not bh_mask[ty][xx]:
                        ch_buf[ty][xx] = ch
                        rgb_buf[ty][xx] = ticker_col

                if webcam_active:
                    draw_rat_webcam_overlay(
                        ch_buf, rgb_buf, split_left, split_mid_y, bh_mask, elapsed, APP_STATE["webcam_until"] - now
                    )
                elif skull_active:
                    draw_rat_skull_overlay(ch_buf, rgb_buf, split_left, split_mid_y, bh_mask, elapsed, gx)
                elif keylog_active:
                    draw_rat_keylogger_overlay(ch_buf, rgb_buf, split_left, split_mid_y, bh_mask, elapsed, mx, my)
                else:
                    if show_szadi:
                        draw_readable_glitch_banner(
                            ch_buf, rgb_buf, cols, rows, ["СЗАДИ"], rat_cx, rat_cy, split_left, split_mid_y - 1, is_in_bh, elapsed, rage
                        )
                    elif show_see_you:
                        draw_readable_glitch_banner(
                            ch_buf, rgb_buf, cols, rows, ["Я ВИЖУ", "ТЕБЯ"], rat_cx, rat_cy, split_left, split_mid_y - 1, is_in_bh, elapsed, rage
                        )
                    elif show_found_text:
                        draw_readable_glitch_banner(
                            ch_buf, rgb_buf, cols, rows, ["ВАС", "НАШЛИ"], rat_cx, rat_cy, split_left, split_mid_y - 1, is_in_bh, elapsed, rage
                        )
                    elif show_turn_text:
                        draw_readable_glitch_banner(
                            ch_buf, rgb_buf, cols, rows, ["ОБЕРНИСЬ"], rat_cx, rat_cy, split_left, split_mid_y - 1, is_in_bh, elapsed, rage
                        )

                    if show_hack_box:
                        box_w = max(24, min(split_left - 4, 48))
                        box_h = 10
                        hx = max(1, min(split_left - box_w - 1, int(rat_cx - box_w // 2)))
                        hy = max(2, min(split_mid_y - box_h - 2, int(rat_cy - box_h // 2)))
                        if hx + box_w < split_left and hy + box_h < split_mid_y:
                            for r_i in range(box_h):
                                yy = hy + r_i
                                for c_i in range(box_w):
                                    xx = hx + c_i
                                    if bh_mask[yy][xx]:
                                        continue
                                    if r_i == 0 or r_i == box_h - 1:
                                        ch_buf[yy][xx] = "+" if (c_i == 0 or c_i == box_w - 1) else "═"
                                        rgb_buf[yy][xx] = (235, 22, 30)
                                    elif c_i == 0 or c_i == box_w - 1:
                                        ch_buf[yy][xx] = "║"
                                        rgb_buf[yy][xx] = (235, 22, 30)
                                    else:
                                        ch_buf[yy][xx] = " "
                                        rgb_buf[yy][xx] = (0, 0, 0)

                            title = f" OVERRIDE // HACKED {hack_pct:3d}% "[: box_w - 4]
                            for i, ch in enumerate(title):
                                if not bh_mask[hy + 1][hx + 2 + i]:
                                    ch_buf[hy + 1][hx + 2 + i] = ch
                                    rgb_buf[hy + 1][hx + 2 + i] = (255, 238, 238)

                            bar_w = box_w - 4
                            filled = int((hack_pct / 100.0) * bar_w)
                            for i in range(bar_w):
                                if not bh_mask[hy + 2][hx + 2 + i]:
                                    ch_buf[hy + 2][hx + 2 + i] = "█" if i < filled else "░"
                                    rgb_buf[hy + 2][hx + 2 + i] = (240, 20, 28) if i < filled else (72, 8, 12)

                            for idx, log_line in enumerate(hack_logs[:6]):
                                clipped = log_line[: box_w - 4]
                                for i, ch in enumerate(clipped):
                                    if not bh_mask[hy + 3 + idx][hx + 2 + i]:
                                        ch_buf[hy + 3 + idx][hx + 2 + i] = ch
                                        rgb_buf[hy + 3 + idx][hx + 2 + i] = (225, 42, 42) if idx % 2 == 0 else (175, 24, 28)

                    if show_ransom_box:
                        box_w = max(26, min(split_left - 4, 52))
                        box_h = 12
                        hx = max(1, min(split_left - box_w - 1, int(rat_cx - box_w // 2)))
                        hy = max(2, min(split_mid_y - box_h - 2, int(rat_cy - box_h // 2)))
                        if hx + box_w < split_left and hy + box_h < split_mid_y:
                            for r_i in range(box_h):
                                yy = hy + r_i
                                for c_i in range(box_w):
                                    xx = hx + c_i
                                    if bh_mask[yy][xx]:
                                        continue
                                    if r_i == 0:
                                        ch_buf[yy][xx] = "╔" if c_i == 0 else ("╗" if c_i == box_w - 1 else "═")
                                        rgb_buf[yy][xx] = (245, 24, 32)
                                    elif r_i == box_h - 1:
                                        ch_buf[yy][xx] = "╚" if c_i == 0 else ("╝" if c_i == box_w - 1 else "═")
                                        rgb_buf[yy][xx] = (245, 24, 32)
                                    elif c_i == 0 or c_i == box_w - 1:
                                        ch_buf[yy][xx] = "║"
                                        rgb_buf[yy][xx] = (245, 24, 32)
                                    elif r_i == 3:
                                        ch_buf[yy][xx] = "═"
                                        rgb_buf[yy][xx] = (175, 16, 22)
                                    else:
                                        ch_buf[yy][xx] = " "
                                        rgb_buf[yy][xx] = (0, 0, 0)

                            blink_alert = (int(elapsed * 4) % 2) == 0
                            rem_sec = max(0, int(3600 - (rat_elapsed % 3600)))
                            mm, ss = divmod(rem_sec, 60)
                            hh, mm = divmod(mm, 60)

                            ransom_lines = [
                                (1, "[ ! ] ВАШИ ФАЙЛЫ ЗАШИФРОВАНЫ [ ! ]", (255, 40, 48) if blink_alert else (255, 235, 235)),
                                (2, "CRITICAL_LOCK // AES-256 + RSA-4096", (200, 35, 42)),
                                (5, "Любые попытки расшифровки приведут", (245, 200, 200)),
                                (6, "к сливу данных и удалению файлов.", (245, 200, 200)),
                                (8, f"ДО УДАЛЕНИЯ: {hh:02d}:{mm:02d}:{ss:02d}", (255, 50, 56)),
                                (10, "ДОСТУП К ДИСКУ C:\\ ЗАБЛОКИРОВАН", (180, 30, 36)),
                            ]
                            inner_w = box_w - 4
                            for row_off, txt, col_rgb in ransom_lines:
                                clipped = txt[:inner_w]
                                tx = hx + 2 + max(0, (inner_w - len(clipped)) // 2)
                                yy = hy + row_off
                                for i, ch in enumerate(clipped):
                                    if not bh_mask[yy][tx + i]:
                                        ch_buf[yy][tx + i] = ch
                                        rgb_buf[yy][tx + i] = col_rgb

                # ==========================================================
                # ЗОНЫ 2, 3, 4 И ЦЕНТР TON 618
                # ==========================================================
                ufo_prog = (
                    max(0.0, min(1.0, (now - APP_STATE["ufo_start"]) / 9.0))
                    if now < APP_STATE["ufo_until"]
                    else -1.0
                )

                apple_tree_zone.render(ch_buf, rgb_buf, elapsed, APP_STATE["golden_tree"], paused)
                hud_zone.render(ch_buf, rgb_buf, elapsed, real_elapsed, mx, my, cursor_col, cursor_row)
                night_forest_zone.render(ch_buf, rgb_buf, elapsed, APP_STATE["blood_moon"], ufo_prog, paused)
                render_ton618_zone(
                    ch_buf, rgb_buf, bh_data, elapsed, smooth_bh_boost,
                    now < APP_STATE["quasar_until"], APP_STATE["hypno_bh"]
                )
                draw_zone_dividers(ch_buf, rgb_buf, cols, rows, split_left, split_right, split_mid_y, bh_mask)

                # W: Метеоритный шторм поверх всех 5 зон
                if APP_STATE["meteor_storm"]:
                    for mt in global_meteors:
                        if not paused:
                            mt[0] += mt[2]
                            mt[1] += mt[3]
                            if mt[0] >= cols + 4 or mt[1] >= rows + 2:
                                mt[0] = random.uniform(-10.0, cols * 0.75)
                                mt[1] = random.uniform(-6.0, 2.0)
                        mx_i, my_i = int(round(mt[0])), int(round(mt[1]))
                        if 0 <= mx_i < cols and 0 <= my_i < rows:
                            ch_buf[my_i][mx_i] = "*"
                            rgb_buf[my_i][mx_i] = (255, 255, 255)
                        for st in range(1, 6):
                            tx = int(round(mt[0] - mt[2] * st * 0.65))
                            ty = int(round(mt[1] - mt[3] * st * 0.65))
                            if 0 <= tx < cols and 0 <= ty < rows:
                                ch_buf[ty][tx] = "\\" if st < 3 else "."
                                rgb_buf[ty][tx] = scale_rgb(mt[4], 1.0 - st * 0.17)

                # T: Глобальная Матрица на весь экран (7 сек)
                if now < APP_STATE["gmatrix_until"]:
                    for gd in global_matrix_drops:
                        if not paused:
                            gd[1] += gd[2]
                            if gd[1] - gd[3] >= rows:
                                gd[1] = random.uniform(-6.0, 0.0)
                        hy_i = int(gd[1])
                        cx_i = gd[0]
                        for t_i in range(gd[3]):
                            yy = hy_i - t_i
                            if 0 <= yy < rows:
                                ch_buf[yy][cx_i] = matrix_glyphs[(cx_i * 11 + yy * 7 + int(real_elapsed * 16)) % len(matrix_glyphs)]
                                if t_i == 0:
                                    rgb_buf[yy][cx_i] = (230, 255, 235)
                                else:
                                    fade = max(0.15, 1.0 - t_i / float(gd[3]))
                                    rgb_buf[yy][cx_i] = scale_rgb((36, 245, 98), fade)

                # R (RGB-радуга) и I (Негатив) — применяем к палитре всего кадра
                if APP_STATE["rgb_mode"] or APP_STATE["invert_mode"]:
                    do_rgb = APP_STATE["rgb_mode"]
                    do_inv = APP_STATE["invert_mode"]
                    t_rgb = real_elapsed * 2.6
                    for y in range(rows):
                        rch = ch_buf[y]
                        rrgb = rgb_buf[y]
                        for x in range(cols):
                            if rch[x] == " ":
                                continue
                            r0, g0, b0 = rrgb[x]
                            if do_rgb:
                                lum = max(0.25, (r0 + g0 + b0) / 765.0)
                                ang = t_rgb + x * 0.06 + y * 0.11
                                r0 = int((128 + 127 * math.sin(ang)) * lum)
                                g0 = int((128 + 127 * math.sin(ang + 2.094)) * lum)
                                b0 = int((128 + 127 * math.sin(ang + 4.188)) * lum)
                            if do_inv:
                                r0, g0, b0 = 255 - r0, 255 - g0, 255 - b0
                            rrgb[x] = (r0, g0, b0)

                # P: Индикатор заморозки времени
                if paused:
                    p_txt = " [ ❚❚ TIME FROZEN // CTRL+ALT+SPACE+P ] "
                    px = max(1, (cols - len(p_txt)) // 2)
                    for i, ch in enumerate(p_txt):
                        if px + i < cols:
                            ch_buf[0][px + i] = ch
                            rgb_buf[0][px + i] = (255, 235, 95)

                # F12: Шпаргалка поверх всех зон (не инвертируется, всегда читаема)
                if APP_STATE["show_help"]:
                    draw_cheatsheet_overlay(ch_buf, rgb_buf, cols, rows, now)

                user32.FillRect(mem_dc, ctypes.byref(full_rc), black_brush)

            # E: Тряска экрана при землетрясении
            quake_on = (now < APP_STATE["quake_until"]) and (not bsod_active)
            qx = random.randint(-9, 9) if quake_on else 0
            qy = random.randint(-6, 6) if quake_on else 0

            # Вывод кадра в двойной буфер
            last_color = -1
            for y in range(rows):
                row_ch = ch_buf[y]
                row_rgb = rgb_buf[y]
                py = y * cell_h + qy
                row_qx = qx + (random.randint(-4, 4) if (quake_on and random.random() < 0.25) else 0)
                x = 0
                while x < cols:
                    if row_ch[x] == " ":
                        x += 1
                        continue
                    r, g, b = row_rgb[x]
                    qr = r & 0xF0
                    qg = g & 0xF0
                    qb = b & 0xF0
                    color = qr | (qg << 8) | (qb << 16)
                    x0 = x
                    x += 1
                    while x < cols:
                        if row_ch[x] == " ":
                            break
                        r2, g2, b2 = row_rgb[x]
                        if (r2 & 0xF0) != qr or (g2 & 0xF0) != qg or (b2 & 0xF0) != qb:
                            break
                        x += 1
                    if color != last_color:
                        gdi32.SetTextColor(mem_dc, color)
                        last_color = color
                    seg = "".join(row_ch[x0:x])
                    gdi32.TextOutW(mem_dc, x0 * cell_w + row_qx, py, seg, x - x0)

            gdi32.BitBlt(hdc, 0, 0, sw, sh, mem_dc, 0, 0, SRCCOPY)

            dt = time.perf_counter() - t0
            if dt < 0.04:
                time.sleep(0.04 - dt)

    finally:
        gdi32.SelectObject(mem_dc, old_font)
        gdi32.SelectObject(mem_dc, old_bmp)
        gdi32.DeleteObject(h_font)
        gdi32.DeleteObject(mem_bmp)
        gdi32.DeleteObject(black_brush)
        gdi32.DeleteObject(bsod_brush)
        gdi32.DeleteDC(mem_dc)
        user32.ReleaseDC(hwnd, hdc)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        err = traceback.format_exc()
        try:
            with open(ERR_FILE, "w", encoding="utf-8") as f:
                f.write(err)
        except Exception:
            pass
        user32.MessageBoxW(None, err, "Wallpaper Error", 0x10)