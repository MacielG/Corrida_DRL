"""Prova do clique do menu com ponteiro REAL (Xvfb): o handler do projeto
lê pygame.mouse.get_pos(), que eventos sintéticos do pygame não movem.
Aqui o ponteiro X é movido de verdade (XWarpPointer) e o clique é um
ButtonPress X genuíno (XSendEvent) sobre a janela do pygame — o caminho
completo do handler roda como num desktop."""
import ctypes
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pygame
pygame.init()
screen = pygame.display.set_mode((800, 600))

from interface_menu import Menu

menu = Menu(800, 600)
menu.draw_menu_inicial(screen)
pygame.display.flip()

X11 = ctypes.CDLL("libX11.so.6")
X11.XOpenDisplay.restype = ctypes.c_void_p
dpy = X11.XOpenDisplay(None)
assert dpy, "sem display X"
win = pygame.display.get_wm_info()["window"]
root = X11.XDefaultRootWindow(ctypes.c_void_p(dpy))

# posição absoluta da janela
class XWindowAttributes(ctypes.Structure):
    _fields_ = [("x", ctypes.c_int), ("y", ctypes.c_int),
                ("width", ctypes.c_int), ("height", ctypes.c_int),
                ("border_width", ctypes.c_int), ("depth", ctypes.c_int),
                ("visual", ctypes.c_void_p), ("root", ctypes.c_ulong),
                ("class_", ctypes.c_int), ("bit_gravity", ctypes.c_int),
                ("win_gravity", ctypes.c_int),
                ("backing_store", ctypes.c_int),
                ("backing_planes", ctypes.c_ulong),
                ("backing_pixel", ctypes.c_ulong),
                ("save_under", ctypes.c_int),
                ("colormap", ctypes.c_ulong), ("map_installed", ctypes.c_int),
                ("map_state", ctypes.c_int), ("all_event_masks", ctypes.c_long),
                ("your_event_mask", ctypes.c_long),
                ("do_not_propagate_mask", ctypes.c_long),
                ("override_redirect", ctypes.c_int),
                ("screen", ctypes.c_void_p)]

attrs = XWindowAttributes()
X11.XGetWindowAttributes(ctypes.c_void_p(dpy), ctypes.c_ulong(win),
                         ctypes.byref(attrs))
origem_x, origem_y = attrs.x, attrs.y


class XButtonEvent(ctypes.Structure):
    _fields_ = [("type", ctypes.c_int), ("serial", ctypes.c_ulong),
                ("send_event", ctypes.c_int), ("display", ctypes.c_void_p),
                ("window", ctypes.c_ulong), ("root", ctypes.c_ulong),
                ("subwindow", ctypes.c_ulong), ("time", ctypes.c_ulong),
                ("x", ctypes.c_int), ("y", ctypes.c_int),
                ("x_root", ctypes.c_int), ("y_root", ctypes.c_int),
                ("state", ctypes.c_uint), ("button", ctypes.c_uint),
                ("same_screen", ctypes.c_int)]


class XEvent(ctypes.Union):
    _fields_ = [("xbutton", XButtonEvent), ("pad", ctypes.c_long * 24)]


ButtonPress = 4
ButtonRelease = 5
Button1Mask = 1 << 8

resultados = {}
for i, (rotulo, rect) in enumerate(menu.menu_btns):
    cx, cy = rect[0] + rect[2] // 2, rect[1] + rect[3] // 2
    X11.XWarpPointer(ctypes.c_void_p(dpy), ctypes.c_ulong(0),
                     ctypes.c_ulong(root), 0, 0, 0, 0,
                     origem_x + cx, origem_y + cy)
    X11.XFlush(ctypes.c_void_p(dpy))
    pygame.event.pump()
    pygame.time.wait(60)
    ev = XEvent()
    ev.xbutton.type = ButtonPress
    ev.xbutton.window = win
    ev.xbutton.root = root
    ev.xbutton.x, ev.xbutton.y = cx, cy
    ev.xbutton.x_root, ev.xbutton.y_root = origem_x + cx, origem_y + cy
    ev.xbutton.button = 1
    ev.xbutton.same_screen = 1
    X11.XSendEvent(ctypes.c_void_p(dpy), ctypes.c_ulong(win), 0,
                   ctypes.c_long(4), ctypes.byref(ev))
    X11.XFlush(ctypes.c_void_p(dpy))
    pygame.time.wait(60)
    retorno = menu.handle_menu_events("menu_inicial", menu.menu_btns)
    resultados[rotulo] = {"esperado": i, "retornado": retorno,
                          "mouse_pos": list(pygame.mouse.get_pos())}
    # solta o botão para o próximo clique
    ev.xbutton.type = ButtonRelease
    X11.XSendEvent(ctypes.c_void_p(dpy), ctypes.c_ulong(win), 0,
                   ctypes.c_long(8), ctypes.byref(ev))
    X11.XFlush(ctypes.c_void_p(dpy))

print(json.dumps(resultados, indent=2, ensure_ascii=False))
ok = all(v["retornado"] == v["esperado"] for v in resultados.values())
print("MENU-CLIQUE-REAL-OK" if ok else "MENU-CLIQUE-REAL-FALHOU")
