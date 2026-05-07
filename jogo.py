import pygame
import random
import math
import sys
sys.setrecursionlimit(10000)
pygame.init()
largura, altura = 1000, 560
tela = pygame.display.set_mode((largura, altura))
pygame.display.set_caption("Game")
clock = pygame.time.Clock()
textura = pygame.image.load("696.jpg").convert()
textura1 = pygame.image.load("flag.png").convert()

#set pixel
def setPixel(superficie, x, y, cor):
    if 0 <= x < superficie.get_width() and 0 <= y < superficie.get_height():
        superficie.set_at((x, y), cor)

#get pixel
def get_pixel(surface, x, y):
    sx, sy = int(x), int(y)
    w, h = surface.get_size()
    if 0 <= sx < w and 0 <= sy < h:
        return surface.get_at((sx, sy))
    return (0, 0, 0, 255)

#dda
def dda(superficie, x0, y0, x1, y1, cor):
    dx = x1 - x0
    dy = y1 - y0
    passos = max(abs(dx), abs(dy))
    if passos == 0:
        setPixel(superficie, x0, y0, cor)
        return
    x_inc = dx / passos
    y_inc = dy / passos
    x = x0
    y = y0
    for _ in range(passos + 1):
        setPixel(superficie, round(x), round(y), cor)
        x += x_inc
        y += y_inc

#floodfill
def flood_fill_iterativo(superficie, x, y, cor_preenchimento, cor_borda):
    largura = superficie.get_width()
    altura = superficie.get_height()
    pilha = [(x, y)]
    while pilha:
        x, y = pilha.pop()
        if not (0 <= x < largura and 0 <= y < altura):
            continue
        cor_atual = superficie.get_at((x, y))[:3]
        if cor_atual == cor_borda or cor_atual == cor_preenchimento:
            continue
        setPixel(superficie, x, y, cor_preenchimento)
        pilha.append((x + 1, y))
        pilha.append((x - 1, y))
        pilha.append((x, y + 1))
        pilha.append((x, y - 1))

#bresenham
def bresenham(superficie, x0, y0, x1, y1, cor):
    steep = abs(y1 - y0) > abs(x1 - x0)
    if steep:
        x0, y0 = y0, x0
        x1, y1 = y1, x1
    if x0 > x1:
        x0, x1 = x1, x0
        y0, y1 = y1, y0
    dx = x1 - x0
    dy = y1 - y0
    ystep = 1 if dy >= 0 else -1
    dy = abs(dy)
    d = 2 * dy - dx
    incE = 2 * dy
    incNE = 2 * (dy - dx)
    y = y0
    for x in range(x0, x1 + 1):
        if steep:
            setPixel(superficie, y, x, cor)
        else:
            setPixel(superficie, x, y, cor)
        if d > 0:
            y += ystep
            d += incNE
        else:
            d += incE

#circuferencia pelo bresenham
def midpoint_circle(superficie, cx, cy, raio, cor):
    cx, cy, raio = int(cx), int(cy), int(raio)
    x = 0
    y = raio
    d = 1 - raio  
    def plot8(px, py):
        setPixel(superficie, cx + px, cy + py, cor)
        setPixel(superficie, cx - px, cy + py, cor)
        setPixel(superficie, cx + px, cy - py, cor)
        setPixel(superficie, cx - px, cy - py, cor)
        setPixel(superficie, cx + py, cy + px, cor)
        setPixel(superficie, cx - py, cy + px, cor)
        setPixel(superficie, cx + py, cy - px, cor)
        setPixel(superficie, cx - py, cy - px, cor)
    plot8(x, y)
    while x < y:
        x += 1
        if d < 0:
            d += 2 * x + 1
        else:
            y -= 1
            d += 2 * (x - y) + 1
        plot8(x, y)

def midpoint_circle_filled(superficie, cx, cy, raio, cor):
    cx, cy, raio = int(cx), int(cy), int(raio)
    if raio < 1:
        return
    x = 0
    y = raio
    d = 1 - raio
    def hline(x0, x1, yy):
        for xx in range(x0, x1 + 1):
            setPixel(superficie, xx, yy, cor)
    hline(cx - raio, cx + raio, cy)
    while x < y:
        x += 1
        if d < 0:
            d += 2 * x + 1
        else:
            y -= 1
            d += 2 * (x - y) + 1
        hline(cx - x, cx + x, cy + y)
        hline(cx - x, cx + x, cy - y)
        hline(cx - y, cx + y, cy + x)
        hline(cx - y, cx + y, cy - x)

def midpoint_ellipse(superficie, cx, cy, rx, ry, cor):
    cx, cy, rx, ry = int(cx), int(cy), int(rx), int(ry)
    if rx < 1 or ry < 1:
        return
    x = 0
    y = ry
    rx2 = rx * rx
    ry2 = ry * ry
    def plot4(px, py):
        setPixel(superficie, cx + px, cy + py, cor)
        setPixel(superficie, cx - px, cy + py, cor)
        setPixel(superficie, cx + px, cy - py, cor)
        setPixel(superficie, cx - px, cy - py, cor)
    d1 = ry2 - rx2 * ry + rx2 / 4.0
    dx = 2 * ry2 * x
    dy = 2 * rx2 * y
    while dx < dy:
        plot4(x, y)
        x += 1
        dx += 2 * ry2
        if d1 < 0:
            d1 += ry2 + dx
        else:
            y -= 1
            dy -= 2 * rx2
            d1 += ry2 + dx - dy
    d2 = ry2 * (x + 0.5) ** 2 + rx2 * (y - 1) ** 2 - rx2 * ry2
    while y >= 0:
        plot4(x, y)
        y -= 1
        dy -= 2 * rx2
        if d2 > 0:
            d2 += rx2 - dy
        else:
            x += 1
            dx += 2 * ry2
            d2 += rx2 - dy + dx

def midpoint_ellipse_filled(superficie, cx, cy, rx, ry, cor):
    cx, cy, rx, ry = int(cx), int(cy), int(rx), int(ry)
    if rx < 1 or ry < 1:
        return
    rx2 = rx * rx
    ry2 = ry * ry
    linhas = {}
    x = 0
    y = ry
    dx = 2 * ry2 * x
    dy = 2 * rx2 * y
    d1 = ry2 - rx2 * ry + rx2 / 4.0
    def marcar(px, py):
        py = int(py)
        if py not in linhas:
            linhas[py] = [cx - abs(int(px)), cx + abs(int(px))]
        else:
            linhas[py][0] = min(linhas[py][0], cx - abs(int(px)))
            linhas[py][1] = max(linhas[py][1], cx + abs(int(px)))
    while dx < dy:
        marcar(x, cy + y)
        marcar(x, cy - y)
        x += 1
        dx += 2 * ry2
        if d1 < 0:
            d1 += ry2 + dx
        else:
            y -= 1
            dy -= 2 * rx2
            d1 += ry2 + dx - dy
    d2 = ry2 * (x + 0.5) ** 2 + rx2 * (y - 1) ** 2 - rx2 * ry2
    while y >= 0:
        marcar(x, cy + y)
        marcar(x, cy - y)
        y -= 1
        dy -= 2 * rx2
        if d2 > 0:
            d2 += rx2 - dy
        else:
            x += 1
            dx += 2 * ry2
            d2 += rx2 - dy + dx
    for py, (x0, x1) in linhas.items():
        for xx in range(x0, x1 + 1):
            setPixel(superficie, xx, py, cor)

#desenhar poligono
def desenhar_poligono(superficie, pontos, cor):
    n = len(pontos)
    for i in range(n):
        x0, y0 = pontos[i]
        x1, y1 = pontos[(i + 1) % n]
        bresenham(superficie, x0, y0, x1, y1, cor)

#scanline
def scanline_fill(superficie, pontos, cor_preenchimento):
    ys = [p[1] for p in pontos]
    y_min = min(ys)
    y_max = max(ys)
    n = len(pontos)
    for y in range(y_min, y_max):
        intersecoes_x = []
        for i in range(n):
            x0, y0 = pontos[i]
            x1, y1 = pontos[(i + 1) % n]
            if y0 == y1:
                continue
            if y0 > y1:
                x0, y0, x1, y1 = x1, y1, x0, y0
            if y < y0 or y >= y1:
                continue
            x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
            intersecoes_x.append(x)
        intersecoes_x.sort()
        for i in range(0, len(intersecoes_x), 2):
            if i + 1 < len(intersecoes_x):
                x_inicio = int(round(intersecoes_x[i]))
                x_fim = int(round(intersecoes_x[i + 1]))
                for x in range(x_inicio, x_fim + 1):
                    setPixel(superficie, x, y, cor_preenchimento)


def scanline_gradient(superficie, pontos, cores):
    n = len(pontos)
    ys = [p[1] for p in pontos]
    y_min = int(min(ys))
    y_max = int(max(ys))

    for y in range(y_min, y_max + 1):
        intersecoes = []  # cada entrada: (x, r, g, b)
        for i in range(n):
            x0, y0 = pontos[i]
            x1, y1 = pontos[(i + 1) % n]
            r0, g0, b0 = cores[i]
            r1, g1, b1 = cores[(i + 1) % n]

            if y0 == y1:
                continue
            if y0 > y1:
                x0, y0, x1, y1 = x1, y1, x0, y0
                r0, g0, b0, r1, g1, b1 = r1, g1, b1, r0, g0, b0

            if y < y0 or y >= y1:
                continue

            t = (y - y0) / (y1 - y0)
            xi = x0 + t * (x1 - x0)
            ri = r0 + t * (r1 - r0)
            gi = g0 + t * (g1 - g0)
            bi = b0 + t * (b1 - b0)
            intersecoes.append((xi, ri, gi, bi))

        intersecoes.sort(key=lambda v: v[0])

        for i in range(0, len(intersecoes) - 1, 2):
            xa, ra, ga, ba = intersecoes[i]
            xb, rb, gb, bb = intersecoes[i + 1]
            x_ini = int(round(xa))
            x_fim = int(round(xb))
            span = x_fim - x_ini
            if span == 0:
                setPixel(superficie, x_ini, y,
                         (int(ra), int(ga), int(ba)))
                continue
            for x in range(x_ini, x_fim + 1):
                t2 = (x - x_ini) / span
                r = int(ra + t2 * (rb - ra))
                g = int(ga + t2 * (gb - ga))
                b = int(ba + t2 * (bb - ba))
                setPixel(superficie, x, y, (r, g, b))

#dda com grossura
def dda_largura(superficie, x0, y0, x1, y1, cor, largura=1):
    dx = x1 - x0
    dy = y1 - y0
    passos = max(abs(dx), abs(dy))
    if passos == 0:
        setPixel(superficie, x0, y0, cor)
        return
    x_inc = dx / passos
    y_inc = dy / passos
    comprimento = math.hypot(dx, dy)
    if comprimento == 0:
        return
    perp_x = -dy / comprimento
    perp_y = dx / comprimento
    for w in range(-largura // 2, largura // 2 + 1):
        x = x0 + perp_x * w
        y = y0 + perp_y * w
        for _ in range(passos + 1):
            setPixel(superficie, round(x), round(y), cor)
            x += x_inc
            y += y_inc

# preencher retangulo
def fill_rect(superficie, x, y, largura, altura, cor):
    pontos = [(x, y), (x + largura, y), (x + largura, y + altura), (x, y + altura)]
    scanline_fill(superficie, pontos, cor)

#desenhar contorno do retangulo
def draw_rect_outline(superficie, x, y, largura, altura, cor):
    pontos = [(x, y), (x + largura, y), (x + largura, y + altura), (x, y + altura)]
    desenhar_poligono(superficie, pontos, cor)

#desenha poligono com grossura
def desenhar_poligono_largura(superficie, pontos, cor, largura=1):
    n = len(pontos)
    for i in range(n):
        x0, y0 = pontos[i]
        x1, y1 = pontos[(i + 1) % n]
        for offset in range(-(largura // 2), (largura // 2) + 1):
            if abs(y1 - y0) > abs(x1 - x0):
                bresenham(superficie, x0 + offset, y0, x1 + offset, y1, cor)
            else:
                bresenham(superficie, x0, y0 + offset, x1, y1 + offset, cor)

#desenha arco
def draw_arc(superficie, cx, cy, rx, ry, ang_ini, ang_fim, cor, passos=60):
    ang_ini_r = math.radians(ang_ini)
    ang_fim_r = math.radians(ang_fim)
    if ang_fim_r < ang_ini_r:
        ang_fim_r += 2 * math.pi
    pontos = []
    for i in range(passos + 1):
        t = ang_ini_r + (ang_fim_r - ang_ini_r) * i / passos
        x = int(cx + rx * math.cos(t))
        y = int(cy - ry * math.sin(t))
        pontos.append((x, y))
    for i in range(len(pontos) - 1):
        x0, y0 = pontos[i]
        x1, y1 = pontos[i + 1]
        bresenham(superficie, x0, y0, x1, y1, cor)

#parte do zoom
def scale_surface_manual(src, new_w, new_h):
    new_w = max(1, int(new_w))
    new_h = max(1, int(new_h))
    src_w = src.get_width()
    src_h = src.get_height()

    dst = pygame.Surface((new_w, new_h))

    if src_w == 0 or src_h == 0:
        return dst

    fx = src_w / new_w
    fy = src_h / new_h

    mapa_x = [min(int(dx * fx), src_w - 1) for dx in range(new_w)]

    src.lock()
    dst.lock()
    try:
        _get = src.get_at
        _put = dst.set_at
        for dy in range(new_h):
            sy = min(int(dy * fy), src_h - 1)
            for dx in range(new_w):
                _put((dx, dy), _get((mapa_x[dx], sy)))
    finally:
        src.unlock()
        dst.unlock()

    return dst

#transformações
def identidade():
    return [[1,0,0],[0,1,0],[0,0,1]]

def translacao(tx, ty):
    return [[1,0,tx],[0,1,ty],[0,0,1]]

def escala(sx, sy):
    return [[sx,0,0],[0,sy,0],[0,0,1]]

def rotacao(theta):
    c = math.cos(theta)
    s = math.sin(theta)
    return [[c,-s,0],[s,c,0],[0,0,1]]

def multiplica_matrizes(a, b):
    r = [[0]*3 for _ in range(3)]
    for i in range(3):
        for j in range(3):
            for k in range(3):
                r[i][j] += a[i][k] * b[k][j]
    return r

#viewport
def janela_viewport(janela, viewport):
    Wxmin, Wymin, Wxmax, Wymax = janela
    Vxmin, Vymin, Vxmax, Vymax = viewport
    sx = (Vxmax - Vxmin) / (Wxmax - Wxmin)
    sy = (Vymin - Vymax) / (Wymax - Wymin)
    m = identidade()
    m = multiplica_matrizes(translacao(-Wxmin, -Wymin), m)
    m = multiplica_matrizes(escala(sx, sy), m)
    m = multiplica_matrizes(translacao(Vxmin, Vymax), m)
    return m

def cria_transformacao():
    return identidade()

def aplica_transformacao(m, pontos):
    novos = []
    for x, y in pontos:
        v = [x, y, 1]
        x_novo = m[0][0]*v[0] + m[0][1]*v[1] + m[0][2]
        y_novo = m[1][0]*v[0] + m[1][1]*v[1] + m[1][2]
        novos.append((x_novo, y_novo))
    return novos

#cohen
INSIDE = 0
LEFT   = 1
RIGHT  = 2
BOTTOM = 4
TOP    = 8

def codigo_regiao(x, y, xmin, ymin, xmax, ymax):
    code = INSIDE
    if x < xmin: code |= LEFT
    elif x > xmax: code |= RIGHT
    if y < ymin: code |= TOP
    elif y > ymax: code |= BOTTOM
    return code

def cohen_sutherland(x0, y0, x1, y1, xmin, ymin, xmax, ymax):
    c0 = codigo_regiao(x0, y0, xmin, ymin, xmax, ymax)
    c1 = codigo_regiao(x1, y1, xmin, ymin, xmax, ymax)
    while True:
        if not (c0 | c1):
            return True, x0, y0, x1, y1
        if c0 & c1:
            return False, None, None, None, None
        c_out = c0 if c0 else c1
        if c_out & TOP:
            x = x0 + (x1 - x0) * (ymin - y0) / (y1 - y0)
            y = ymin
        elif c_out & BOTTOM:
            x = x0 + (x1 - x0) * (ymax - y0) / (y1 - y0)
            y = ymax
        elif c_out & RIGHT:
            y = y0 + (y1 - y0) * (xmax - x0) / (x1 - x0)
            x = xmax
        elif c_out & LEFT:
            y = y0 + (y1 - y0) * (xmin - x0) / (x1 - x0)
            x = xmin
        if c_out == c0:
            x0, y0 = x, y
            c0 = codigo_regiao(x0, y0, xmin, ymin, xmax, ymax)
        else:
            x1, y1 = x, y
            c1 = codigo_regiao(x1, y1, xmin, ymin, xmax, ymax)

#const
SKY_TOP      = (20,  24,  60)
ARCHER_COL   = (50,  180,  80)
SKY_BOT      = (60,  40,  90)
GROUND_COL   = (55,  40,  20)
GRASS_COL    = (40,  80,  30)
CASTLE_DARK  = (50,  45,  55)
CASTLE_MID   = (80,  72,  85)
CASTLE_LIGHT = (110, 100, 115)
BRIDGE_COL   = (110,  70,  25)
BRIDGE_EDGE  = (80,   50,  15)
ENEMY_BODY   = (200,  50,  40)
ENEMY_DARK   = (140,  25,  20)
ENEMY_ELITE  = (180,  80, 200)
WHITE        = (255, 255, 255)
BLACK        = (0,   0,   0)
YELLOW       = (255, 220,  50)
RED_UI       = (200,  40,  40)
GREEN_UI     = (40, 200,  80)
ORANGE_UI    = (220, 140,  30)
ARROW_COL    = (200, 160,  60)
CURSOR_COL   = (255, 220,  80)

FONT_SM = pygame.font.SysFont("segoeui", 18)
FONT_MD = pygame.font.SysFont("segoeui", 24, bold=True)
FONT_XL = pygame.font.SysFont("segoeui", 64, bold=True)

GROUND_Y   = altura - 80
CASTLE_X   = 760
CASTLE_Y   = GROUND_Y - 220
CASTLE_W   = largura - CASTLE_X
CASTLE_H   = 220
GATE_X     = CASTLE_X + 10
GATE_W     = 60
GATE_H     = 80
GATE_TOP_Y = GROUND_Y - GATE_H
PIVOT_X      = CASTLE_X
PIVOT_Y      = GROUND_Y
BRIDGE_LEN   = 160
BRIDGE_THICK = 18
BRIDGE_CRUSH_LEFT = PIVOT_X - BRIDGE_LEN - 10

def _desenhar_escudo(sup, cx, cy, s, theta, clip_xmin, clip_ymin, clip_xmax, clip_ymax):
    contorno = [
        (0, -50), (38, -30), (38, 18), (0, 50), (-38, 18), (-38, -30),
    ]
    m = identidade()
    m = multiplica_matrizes(escala(s, s), m)
    m = multiplica_matrizes(rotacao(theta), m)
    m = multiplica_matrizes(translacao(cx, cy), m)
    pts = [(int(x), int(y)) for x, y in aplica_transformacao(m, contorno)]
    n   = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        visivel, rx0, ry0, rx1, ry1 = cohen_sutherland(
            float(x0), float(y0), float(x1), float(y1),
            float(clip_xmin), float(clip_ymin),
            float(clip_xmax), float(clip_ymax)
        )
        if visivel:
            bresenham(sup, int(rx0), int(ry0), int(rx1), int(ry1), WHITE)
    seed_x = int(sum(p[0] for p in aplica_transformacao(m, contorno)) / n)
    seed_y = int(sum(p[1] for p in aplica_transformacao(m, contorno)) / n)
    if clip_xmin < seed_x < clip_xmax and clip_ymin < seed_y < clip_ymax:
        flood_fill_iterativo(sup, seed_x, seed_y, CASTLE_MID, WHITE)
    cruz_local = [((0, -28), (0, 28)), ((-18, 0), (18, 0))]
    for (ax, ay), (bx, by) in cruz_local:
        px0, py0 = aplica_transformacao(m, [(ax, ay)])[0]
        px1, py1 = aplica_transformacao(m, [(bx, by)])[0]
        visivel, rx0, ry0, rx1, ry1 = cohen_sutherland(
            float(px0), float(py0), float(px1), float(py1),
            float(clip_xmin), float(clip_ymin),
            float(clip_xmax), float(clip_ymax)
        )
        if visivel:
            bresenham(sup, int(rx0), int(ry0), int(rx1), int(ry1), CASTLE_LIGHT)


def _desenhar_ornamentos_abertura(sup, tempo, clip_xmin, clip_ymin, clip_xmax, clip_ymax):
    lua_cx = largura // 2
    lua_cy = altura // 2 - 160
    lua_r  = int(28 + 4 * math.sin(tempo * 1.4))

    if clip_xmin < lua_cx + lua_r and lua_cx - lua_r < clip_xmax and \
       clip_ymin < lua_cy + lua_r and lua_cy - lua_r < clip_ymax:
        midpoint_circle(sup, lua_cx, lua_cy, lua_r, YELLOW)
        seed_ok = (clip_xmin < lua_cx < clip_xmax and clip_ymin < lua_cy < clip_ymax)
        if seed_ok:
            flood_fill_iterativo(sup, lua_cx, lua_cy, (240, 200, 40), YELLOW)
        midpoint_circle(sup, lua_cx, lua_cy, lua_r + 6, (180, 150, 20))

    cantos = [
        (clip_xmin + 40, clip_ymin + 40),
        (clip_xmax - 40, clip_ymin + 40),
        (clip_xmin + 40, clip_ymax - 40),
        (clip_xmax - 40, clip_ymax - 40),
    ]
    for (ocx, ocy) in cantos:
        if clip_xmin + 5 < ocx < clip_xmax - 5 and clip_ymin + 5 < ocy < clip_ymax - 5:
            r_canto = 14
            midpoint_circle(sup, ocx, ocy, r_canto, (100, 80, 140))
            seed_ok = (clip_xmin < ocx < clip_xmax and clip_ymin < ocy < clip_ymax)
            if seed_ok:
                flood_fill_iterativo(sup, ocx, ocy, (60, 40, 80), (100, 80, 140))
            midpoint_circle(sup, ocx, ocy, r_canto - 5, (140, 110, 180))

    elipse_cx = largura // 2
    elipse_cy = clip_ymin + 8
    elipse_rx = int((clip_xmax - clip_xmin) * 0.38)
    elipse_ry = int(30 + 8 * math.sin(tempo * 0.9))
    if elipse_rx > 4 and elipse_ry > 4:
        midpoint_ellipse(sup, elipse_cx, elipse_cy, elipse_rx, elipse_ry, (90, 70, 120))

    elipse2_cx = largura // 2
    elipse2_cy = clip_ymax - 8
    elipse2_rx = int((clip_xmax - clip_xmin) * 0.28)
    elipse2_ry = int(20 + 5 * math.sin(tempo * 1.1 + 1.0))
    if elipse2_rx > 4 and elipse2_ry > 4:
        midpoint_ellipse(sup, elipse2_cx, elipse2_cy, elipse2_rx, elipse2_ry, (90, 70, 120))

    estrelas_pos = [
        (largura // 2 - 300, altura // 2 - 60),
        (largura // 2 + 300, altura // 2 - 60),
        (largura // 2,       altura // 2 + 160),
    ]
    for (ex, ey) in estrelas_pos:
        if not (clip_xmin < ex < clip_xmax and clip_ymin < ey < clip_ymax):
            continue
        r_est = 10
        for ang_deg in range(0, 360, 72):
            ang = math.radians(ang_deg)
            ang2 = math.radians(ang_deg + 36)
            px_out = int(ex + r_est * math.cos(ang))
            py_out = int(ey - r_est * math.sin(ang))
            px_in  = int(ex + (r_est // 2) * math.cos(ang2))
            py_in  = int(ey - (r_est // 2) * math.sin(ang2))
            px_next = int(ex + r_est * math.cos(math.radians(ang_deg + 72)))
            py_next = int(ey - r_est * math.sin(math.radians(ang_deg + 72)))
            vis1, rx0, ry0, rx1, ry1 = cohen_sutherland(
                float(px_out), float(py_out), float(px_in), float(py_in),
                float(clip_xmin), float(clip_ymin), float(clip_xmax), float(clip_ymax))
            if vis1:
                bresenham(sup, int(rx0), int(ry0), int(rx1), int(ry1), YELLOW)
            vis2, rx0, ry0, rx1, ry1 = cohen_sutherland(
                float(px_in), float(py_in), float(px_next), float(py_next),
                float(clip_xmin), float(clip_ymin), float(clip_xmax), float(clip_ymax))
            if vis2:
                bresenham(sup, int(rx0), int(ry0), int(rx1), int(ry1), YELLOW)

def animacao_abertura():
    DURACAO   = 2.5
    FADE_DUR  = 0.8
    tempo     = 0.0

    fundo = pygame.Surface((largura, altura))
    for i in range(altura):
        t  = i / altura
        r  = int(SKY_TOP[0] + (SKY_BOT[0] - SKY_TOP[0]) * t)
        gv = int(SKY_TOP[1] + (SKY_BOT[1] - SKY_TOP[1]) * t)
        b  = int(SKY_TOP[2] + (SKY_BOT[2] - SKY_TOP[2]) * t)
        dda(fundo, 0, i, largura, i, (r, gv, b))

    escudos = [
        (largura // 2,       altura // 2,       0.0),
        (largura // 2 - 220, altura // 2 - 80,  0.4),
        (largura // 2 + 220, altura // 2 - 80,  0.7),
        (largura // 2 - 130, altura // 2 + 110, 1.0),
        (largura // 2 + 130, altura // 2 + 110, 1.3),
    ]

    running = True
    while running:
        dt = min(clock.tick(60) / 1000.0, 0.05)
        tempo += dt

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                running = False

        if tempo >= DURACAO + FADE_DUR:
            running = False

        tela.blit(fundo, (0, 0))

        prog = min(1.0, tempo / DURACAO)
        clip_hw = int(largura  / 2 * prog)
        clip_hh = int(altura   / 2 * prog)
        clip_xmin = largura // 2 - clip_hw
        clip_ymin = altura  // 2 - clip_hh
        clip_xmax = largura // 2 + clip_hw
        clip_ymax = altura  // 2 + clip_hh

        if prog < 0.98:
            desenhar_poligono_largura(tela, [
                (clip_xmin, clip_ymin), (clip_xmax, clip_ymin),
                (clip_xmax, clip_ymax), (clip_xmin, clip_ymax)
            ], (80, 70, 100), 2)

        if prog > 0.1:
            _desenhar_ornamentos_abertura(
                tela, tempo,
                clip_xmin, clip_ymin, clip_xmax, clip_ymax
            )

        for cx_e, cy_e, fase in escudos:
            t_local = max(0.0, tempo - fase)
            if t_local <= 0:
                continue
            s_val = min(1.0, t_local / 0.6)
            theta_val = (1.0 - s_val) * 2 * math.pi
            _desenhar_escudo(tela, cx_e, cy_e, s_val, theta_val,
                             clip_xmin, clip_ymin, clip_xmax, clip_ymax)

        if prog > 0.5:
            alpha_titulo = int(255 * min(1.0, (prog - 0.5) / 0.5))
            surf_titulo  = pygame.Surface((largura, 80), pygame.SRCALPHA)
            txt = FONT_XL.render("CASTELO", True, YELLOW)
            surf_titulo.set_alpha(alpha_titulo)
            surf_titulo.blit(txt, (largura // 2 - txt.get_width() // 2, 0))
            tela.blit(surf_titulo, (0, altura // 2 - 180))

        if tempo > DURACAO:
            fade_prog = min(1.0, (tempo - DURACAO) / FADE_DUR)
            overlay = pygame.Surface((largura, altura))
            overlay.fill((0, 0, 0))
            overlay.set_alpha(int(255 * fade_prog))
            tela.blit(overlay, (0, 0))

        pygame.display.flip()

#scanline aplicando a textura
def scanline_texture(superficie, pontos, uvs, textura):
    n = len(pontos)
    tex_w, tex_h = textura.get_width(), textura.get_height()
    ys = [p[1] for p in pontos]
    y_min = int(min(ys))
    y_max = int(max(ys))

    for y in range(y_min, y_max):
        inter = []
        for i in range(n):
            x0, y0 = pontos[i]
            x1, y1 = pontos[(i + 1) % n]
            u0, v0 = uvs[i]
            u1, v1 = uvs[(i + 1) % n]
            if y0 == y1:
                continue
            if y0 > y1:
                x0, y0, x1, y1 = x1, y1, x0, y0
                u0, v0, u1, v1 = u1, v1, u0, v0
            if y < y0 or y >= y1:
                continue
            t = (y - y0) / (y1 - y0)
            x = x0 + t * (x1 - x0)
            u = u0 + t * (u1 - u0)
            v = v0 + t * (v1 - v0)
            inter.append((x, u, v))
        inter.sort(key=lambda i: i[0])
        for i in range(0, len(inter), 2):
            if i + 1 >= len(inter):
                continue
            x_start, u_start, v_start = inter[i]
            x_end,   u_end,   v_end   = inter[i + 1]
            if x_start == x_end:
                continue
            for x in range(int(x_start), int(x_end) + 1):
                t = (x - x_start) / (x_end - x_start)
                u = u_start + t * (u_end - u_start)
                v = v_start + t * (v_end - v_start)
                tx = int(u * (tex_w - 1))
                ty = int(v * (tex_h - 1))
                if 0 <= tx < tex_w and 0 <= ty < tex_h:
                    cor = textura.get_at((tx, ty))
                    setPixel(superficie, x, y, cor)

def copy_surface_manual(src, dst, offset_x=0, offset_y=0):
    sw = src.get_width()
    sh = src.get_height()
    dw = dst.get_width()
    dh = dst.get_height()
    src.lock()
    dst.lock()
    try:
        for sy in range(sh):
            dy = sy + offset_y
            if dy < 0 or dy >= dh:
                continue
            for sx in range(sw):
                dx = sx + offset_x
                if dx < 0 or dx >= dw:
                    continue
                cor = get_pixel(src, sx, sy)
                setPixel(dst, dx, dy, cor)
    finally:
        src.unlock()
        dst.unlock()

def zoom_surface_janela_viewport(src, zoom_fator, viewport):
    vp_x0, vp_y0, vp_x1, vp_y1 = viewport
    vp_w = vp_x1 - vp_x0
    vp_h = vp_y1 - vp_y0
    src_w = src.get_width()
    src_h = src.get_height()
    cx_mundo = src_w / 2.0
    cy_mundo = src_h / 2.0

    hw = (src_w / 2.0) * zoom_fator  
    hh = (src_h / 2.0) * zoom_fator  


    Wxmin = cx_mundo - hw
    Wymin = cy_mundo - hh
    Wxmax = cx_mundo + hw
    Wymax = cy_mundo + hh

    janela_w = Wxmax - Wxmin   
    janela_h = Wymax - Wymin   

    rx = janela_w / vp_w   
    ry = janela_h / vp_h   

 
    mapa_x = []
    for dx in range(vp_w):
        sx = Wxmin + dx * rx          
        sx = max(0, min(int(sx), src_w - 1))
        mapa_x.append(sx)

    dst = pygame.Surface((vp_w, vp_h))

    src.lock()
    dst.lock()
    try:
        _get = src.get_at
        _put = dst.set_at
        for dy in range(vp_h):
            sy = Wymin + dy * ry      
            sy = max(0, min(int(sy), src_h - 1))
            for dx in range(vp_w):
                _put((dx, dy), _get((mapa_x[dx], sy)))
    finally:
        src.unlock()
        dst.unlock()

    return dst



def rasteriza_janela_viewport(src, janela, viewport, dst):
    Wxmin, Wymin, Wxmax, Wymax = janela
    Vxmin, Vymin, Vxmax, Vymax = viewport

    janela_w = Wxmax - Wxmin
    janela_h = Wymax - Wymin
    vp_w     = int(Vxmax - Vxmin)
    vp_h     = int(Vymax - Vymin)

    if janela_w <= 0 or janela_h <= 0 or vp_w <= 0 or vp_h <= 0:
        return

    rx = janela_w / vp_w   
    ry = janela_h / vp_h

    mapa_x = []
    for vx in range(vp_w):
        wx = Wxmin + vx * rx
        mapa_x.append(max(0, min(int(wx), src.get_width()  - 1)))

    src.lock()
    dst.lock()
    try:
        for vy in range(vp_h):
            wy = Wymin + vy * ry
            wy_int = max(0, min(int(wy), src.get_height() - 1))
            for vx in range(vp_w):
                cor = src.get_at((mapa_x[vx], wy_int))   
                setPixel(dst, int(Vxmin) + vx,           
                               int(Vymin) + vy, cor)
    finally:
        src.unlock()
        dst.unlock()

def animacao_zoom_inicio(cena_surf):
    DURACAO = 1.8
    tempo   = 0.0

    Vxmin, Vymin = 0, 0
    Vxmax, Vymax = largura, altura


    cena_poligono = [
        (0,       0),
        (largura, 0),
        (largura, altura),
        (0,       altura),
    ]

    cx_mundo = largura  / 2.0
    cy_mundo = altura / 2.0

    while True:
        dt = min(clock.tick(60) / 1000.0, 0.05)
        tempo += dt

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                tela.blit(cena_surf, (0, 0))
                pygame.display.flip()
                return

        if tempo >= DURACAO:
            tela.blit(cena_surf, (0, 0))
            pygame.display.flip()
            return

        prog       = tempo / DURACAO
        prog_suave = 1.0 - (1.0 - prog) ** 3
        zoom_fator = 2.5 - 1.5 * prog_suave  # 2.5 → 1.0

        hw = (largura  / 2.0) * zoom_fator
        hh = (altura / 2.0) * zoom_fator

        Wxmin = cx_mundo - hw
        Wymin = cy_mundo - hh
        Wxmax = cx_mundo + hw
        Wymax = cy_mundo + hh

        janela  = (Wxmin, Wymin, Wxmax, Wymax)
        viewport = (Vxmin, Vymin, Vxmax, Vymax)

        m = janela_viewport(janela, viewport)

        pts_viewport = aplica_transformacao(m, cena_poligono)
        pts_viewport_int = [(int(x), int(y)) for x, y in pts_viewport]

        uvs = [(0.0, 1.0), (1.0, 1.0), (1.0, 0.0), (0.0, 0.0)]

        tela.fill((0, 0, 0))

        n = len(pts_viewport_int)
        for i in range(n):
            x0, y0 = pts_viewport_int[i]
            x1, y1 = pts_viewport_int[(i + 1) % n]
            vis, rx0, ry0, rx1, ry1 = cohen_sutherland(
                float(x0), float(y0), float(x1), float(y1),
                float(Vxmin), float(Vymin), float(Vxmax), float(Vymax)
            )
            if vis:
                bresenham(tela, int(rx0), int(ry0), int(rx1), int(ry1), WHITE)

        scanline_texture(tela, pts_viewport_int, uvs, cena_surf)

        txt = FONT_SM.render("Iniciando...", True, YELLOW)
        tela.blit(txt, (largura // 2 - txt.get_width() // 2, altura - 40))

        pygame.display.flip()


#sistema de card
CATALOGO_CARDS = [
    {
        "id": "mais_dano",
        "titulo": "FLECHA AFIADA",
        "desc": "+1 de dano por flecha",
        "icone": "flecha",
        "cor": (220, 140, 30),
        "cor_escura": (110, 65, 8),
    },
    {
        "id": "tiro_rapido",
        "titulo": "TIRO RAPIDO",
        "desc": "Cooldown de flecha -40%",
        "icone": "relogio",
        "cor": (40, 180, 220),
        "cor_escura": (15, 80, 120),
    },
    {
        "id": "vendaval",
        "titulo": "vendaval",
        "desc": "Dispara 3 flechas em leque",
        "icone": "vendaval",
        "cor": (180, 80, 200),
        "cor_escura": (80, 25, 110),
    },
    {
        "id": "muralha_hp",
        "titulo": "Conserto do portão",
        "desc": "O portão recupera +30 HP",
        "icone": "escudo",
        "cor": (40, 180, 80),
        "cor_escura": (15, 85, 35),
    },
    {
        "id": "castelo_hp",
        "titulo": "CORACAO DO CASTELO",
        "desc": "Castelo recupera 1 de vida do castelo",
        "icone": "coracao",
        "cor": (200, 40, 60),
        "cor_escura": (100, 10, 25),
    },
    {
        "id": "ponte_forte",
        "titulo": "Portão DE ACO",
        "desc": "O portão ganha +50 HP max",
        "icone": "escudo",
        "cor": (100, 120, 200),
        "cor_escura": (40, 50, 110),
    },
    {
        "id": "recarga_ponte",
        "titulo": "MECANISMO RAPIDO",
        "desc": "Cooldown do portão -30%",
        "icone": "relogio",
        "cor": (60, 200, 160),
        "cor_escura": (15, 95, 75),
    },
    
]

def _desenhar_icone_flecha(sup, cx, cy, cor):
    pts = [
        (cx+14, cy),
        (cx+2,  cy-8),
        (cx+2,  cy-3),
        (cx-14, cy-3),
        (cx-14, cy+3),
        (cx+2,  cy+3),
        (cx+2,  cy+8),
    ]
    scanline_fill(sup, pts, cor)
    desenhar_poligono(sup, pts, WHITE)

def _desenhar_icone_escudo(sup, cx, cy, cor):
    pts = [
        (cx,    cy-18),
        (cx+14, cy-10),
        (cx+14, cy+4),
        (cx,    cy+18),
        (cx-14, cy+4),
        (cx-14, cy-10),
    ]
    scanline_fill(sup, pts, cor)
    desenhar_poligono(sup, pts, WHITE)
    bresenham(sup, cx, cy-12, cx, cy+10, WHITE)
    bresenham(sup, cx-8, cy-2, cx+8, cy-2, WHITE)

def _desenhar_icone_coracao(sup, cx, cy, cor):
    midpoint_circle_filled(sup, cx-6, cy-3, 8, cor)
    midpoint_circle_filled(sup, cx+6, cy-3, 8, cor)
    pts_tri = [(cx-13, cy-1), (cx+13, cy-1), (cx, cy+15)]
    scanline_fill(sup, pts_tri, cor)
    midpoint_circle_filled(sup, cx, cy-3, 3, (255, 200, 200))

def _desenhar_icone_relogio(sup, cx, cy, cor):
    midpoint_circle_filled(sup, cx, cy, 14, cor)
    midpoint_circle_filled(sup, cx, cy, 11, (20, 20, 40))
    bresenham(sup, cx, cy, cx+7, cy-5, WHITE)
    bresenham(sup, cx, cy, cx,   cy-9, WHITE)
    midpoint_circle_filled(sup, cx, cy, 2, WHITE)

def _desenhar_icone_vendaval(sup, cx, cy, cor):
    for ang_off in (-28, 0, 28):
        ang = math.radians(ang_off)
        ex = int(cx + math.cos(ang) * 16)
        ey = int(cy - math.sin(ang) * 16)
        dda_largura(sup, cx-10, cy, ex, ey, cor, 3)
        midpoint_circle_filled(sup, ex, ey, 3, WHITE)

def _desenhar_icone_card(sup, cx, cy, tipo, cor):
    if tipo == "flecha":
        _desenhar_icone_flecha(sup, cx, cy, cor)
    elif tipo == "escudo":
        _desenhar_icone_escudo(sup, cx, cy, cor)
    elif tipo == "coracao":
        _desenhar_icone_coracao(sup, cx, cy, cor)
    elif tipo == "relogio":
        _desenhar_icone_relogio(sup, cx, cy, cor)
    elif tipo == "vendaval":
        _desenhar_icone_vendaval(sup, cx, cy, cor)


def sortear_cards(n=3, excluir_ids=None):
    if excluir_ids is None:
        excluir_ids = []
    pool = [c for c in CATALOGO_CARDS if c["id"] not in excluir_ids]
    random.shuffle(pool)
    return pool[:n]

    
def _aplicar_card(card, g):
    cid = card["id"]
    if cid == "mais_dano":
        g["bonus_dano"] = g.get("bonus_dano", 0) + 1
    elif cid == "tiro_rapido":
        g["bonus_cd_fator"] = g.get("bonus_cd_fator", 1.0) * 0.6
    elif cid == "vendaval":
        g["vendaval"] = True
    elif cid == "muralha_hp":
        g["bridge"].hp = min(g["bridge"].MAX_HP, g["bridge"].hp + 30)
        if g["bridge"].hp > 0:
            g["bridge"].wall_alive = True
    elif cid == "castelo_hp":
        g["castle_hp"] = min(g["castle_hp"] + 1, 6)
    elif cid == "ponte_forte":
        g["bridge"].MAX_HP += 50
        g["bridge"].hp = min(g["bridge"].hp + 50, g["bridge"].MAX_HP)
    elif cid == "recarga_ponte":
        g["bridge"].COOLDOWN = max(0.8, g["bridge"].COOLDOWN * 0.7)



def _animacao_confirmacao_card(card, fundo_snap):
    FONT_C = pygame.font.SysFont("segoeui", 38, bold=True)
    t = 0.0
    while t < 1.0:
        dt = min(clock.tick(60) / 1000.0, 0.05)
        t += dt
        prog = min(1.0, t / 1.0)
        alpha_ov = int(180 * max(0, 1.0 - prog * 1.4))
        tela.blit(fundo_snap, (0, 0))
        if alpha_ov > 0:
            ov = pygame.Surface((largura, altura))
            ov.fill((0, 0, 0))
            ov.set_alpha(alpha_ov)
            tela.blit(ov, (0, 0))
        scale = 1.0 + 0.4 * (1.0 - prog)
        alpha_txt = int(255 * max(0, 1.0 - prog))
        txt = FONT_C.render(f"{card['titulo']} ativado!", True, card["cor"])
        sw = max(1, int(txt.get_width() * scale))
        sh = max(1, int(txt.get_height() * scale))
        txt_scaled = scale_surface_manual(txt, sw, sh)
        txt_scaled.set_alpha(alpha_txt)
        tela.blit(txt_scaled, (largura // 2 - sw // 2, altura // 2 - sh // 2))
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
        pygame.display.flip()


def tela_de_cards(cards_sorteados, g, fundo_snap):
    FONT_CARD_T  = pygame.font.SysFont("segoeui", 19, bold=True)
    FONT_CARD_D  = pygame.font.SysFont("segoeui", 14)
    FONT_TITULO_C = pygame.font.SysFont("segoeui", 30, bold=True)
    FONT_HINT    = pygame.font.SysFont("segoeui", 15)
    FONT_NUM     = pygame.font.SysFont("segoeui", 22, bold=True)

    CARD_W, CARD_H = 195, 270
    CARD_GAP = 28
    total_w = CARD_W * 3 + CARD_GAP * 2
    card_start_x = largura // 2 - total_w // 2

    selecionado = None
    hover_idx   = -1
    anim_t      = 0.0

    while selecionado is None:
        dt = min(clock.tick(60) / 1000.0, 0.05)
        anim_t += dt
        mx, my = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_1, pygame.K_KP1):
                    selecionado = 0
                elif event.key in (pygame.K_2, pygame.K_KP2):
                    selecionado = 1
                elif event.key in (pygame.K_3, pygame.K_KP3):
                    selecionado = 2
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i in range(3):
                    cx_card = card_start_x + i * (CARD_W + CARD_GAP)
                    cy_card = altura // 2 - CARD_H // 2
                    if cx_card <= mx <= cx_card + CARD_W and cy_card <= my <= cy_card + CARD_H:
                        selecionado = i

        tela.blit(fundo_snap, (0, 0))
        ov = pygame.Surface((largura, altura))
        ov.fill((0, 0, 10))
        ov.set_alpha(170)
        tela.blit(ov, (0, 0))

        titulo_surf = FONT_TITULO_C.render("ESCOLHA UMA VANTAGEM", True, YELLOW)
        tela.blit(titulo_surf, (largura // 2 - titulo_surf.get_width() // 2,
                                altura // 2 - CARD_H // 2 - 58))

        hint_surf = FONT_HINT.render("Clique no card ou pressione  1  2  3", True, (140, 140, 160))
        tela.blit(hint_surf, (largura // 2 - hint_surf.get_width() // 2,
                               altura // 2 + CARD_H // 2 + 14))

        hover_idx = -1
        for i in range(3):
            cx_card = card_start_x + i * (CARD_W + CARD_GAP)
            cy_card = altura // 2 - CARD_H // 2
            if cx_card <= mx <= cx_card + CARD_W and cy_card <= my <= cy_card + CARD_H:
                hover_idx = i

        for i, card in enumerate(cards_sorteados):
            is_hover = (i == hover_idx)
            cx_card  = card_start_x + i * (CARD_W + CARD_GAP)
            elev     = 12 if is_hover else 0
            cy_card  = altura // 2 - CARD_H // 2 - elev

            sombra_pts = [
                (cx_card + 8,         cy_card + 8),
                (cx_card + CARD_W + 8, cy_card + 8),
                (cx_card + CARD_W + 8, cy_card + CARD_H + 8),
                (cx_card + 8,          cy_card + CARD_H + 8),
            ]
            scanline_fill(tela, sombra_pts, (0, 0, 0))

            cor_fundo = (30, 22, 50) if not is_hover else (45, 32, 70)
            card_pts = [
                (cx_card,          cy_card),
                (cx_card + CARD_W, cy_card),
                (cx_card + CARD_W, cy_card + CARD_H),
                (cx_card,          cy_card + CARD_H),
            ]
            scanline_fill(tela, card_pts, cor_fundo)

            borda_cor   = card["cor"] if is_hover else (70, 60, 95)
            borda_larg  = 3 if is_hover else 1
            desenhar_poligono_largura(tela, card_pts, borda_cor, borda_larg)

            num_surf = FONT_NUM.render(str(i + 1), True,
                                       card["cor"] if is_hover else (120, 110, 140))
            tela.blit(num_surf, (cx_card + 8, cy_card + 6))

            faixa_pts = [
                (cx_card + 1,         cy_card + 1),
                (cx_card + CARD_W - 1, cy_card + 1),
                (cx_card + CARD_W - 1, cy_card + 88),
                (cx_card + 1,          cy_card + 88),
            ]
            if is_hover:
                pulso = 0.55 + 0.45 * math.sin(anim_t * 5.5)
                fc = (
                    int(card["cor"][0] * pulso + card["cor_escura"][0] * (1 - pulso)),
                    int(card["cor"][1] * pulso + card["cor_escura"][1] * (1 - pulso)),
                    int(card["cor"][2] * pulso + card["cor_escura"][2] * (1 - pulso)),
                )
            else:
                fc = card["cor_escura"]
            scanline_fill(tela, faixa_pts, fc)

            icx = cx_card + CARD_W // 2
            icy = cy_card + 46
            _desenhar_icone_card(tela, icx, icy, card["icone"], WHITE)

            sep_y = cy_card + 93
            dda_largura(tela, cx_card + 8, sep_y, cx_card + CARD_W - 8, sep_y,
                        card["cor"], 1)

            t_surf = FONT_CARD_T.render(card["titulo"], True,
                                         card["cor"] if is_hover else WHITE)
            tela.blit(t_surf, (cx_card + CARD_W // 2 - t_surf.get_width() // 2,
                                cy_card + 100))

            d_surf = FONT_CARD_D.render(card["desc"], True, (175, 165, 195))
            tela.blit(d_surf, (cx_card + CARD_W // 2 - d_surf.get_width() // 2,
                                cy_card + 128))

            if is_hover:
                for _ in range(2):
                    px2 = cx_card + random.randint(4, CARD_W - 4)
                    py2 = cy_card + random.randint(4, 82)
                    midpoint_circle_filled(tela, px2, py2, random.randint(1, 2), card["cor"])

            if is_hover:
                rodape_pts = [
                    (cx_card + 1,          cy_card + CARD_H - 36),
                    (cx_card + CARD_W - 1, cy_card + CARD_H - 36),
                    (cx_card + CARD_W - 1, cy_card + CARD_H - 1),
                    (cx_card + 1,           cy_card + CARD_H - 1),
                ]
                scanline_fill(tela, rodape_pts, card["cor_escura"])
                sel_surf = FONT_CARD_D.render("SELECIONAR", True, WHITE)
                tela.blit(sel_surf, (cx_card + CARD_W // 2 - sel_surf.get_width() // 2,
                                      cy_card + CARD_H - 27))

        draw_crosshair(mx, my)
        pygame.display.flip()

    card_escolhido = cards_sorteados[selecionado]
    _aplicar_card(card_escolhido, g)
    _animacao_confirmacao_card(card_escolhido, fundo_snap)


class Particle:
    def __init__(self, x, y, color):
        self.x    = x + random.uniform(-6, 6)
        self.y    = y + random.uniform(-4, 4)
        self.vx   = random.uniform(-3.5, 3.5)
        self.vy   = random.uniform(-6, -1)
        self.col  = color
        self.life = random.uniform(0.5, 1.0)
        self.r    = random.uniform(3, 7)

    def update(self, dt):
        self.vy   += 12 * dt
        self.x    += self.vx * dt * 60
        self.y    += self.vy * dt * 60
        self.life -= dt * 1.6
        self.r    *= (1 - dt * 1.2)

    def draw(self):
        if self.life <= 0 or self.r < 0.5:
            return
        midpoint_circle_filled(tela, self.x, self.y, self.r, self.col)

class PlayerArrow:
    SPEED = 620
    def __init__(self, ox, oy, tx, ty):
        dx   = tx - ox
        dy   = ty - oy
        dist = max(1, math.hypot(dx, dy))
        self.x   = float(ox)
        self.y   = float(oy)
        self.vx  = dx / dist * self.SPEED
        self.vy  = dy / dist * self.SPEED
        self.ang = math.atan2(dy, dx)
        self.alive = True

    def update(self, dt, enemies, particles):
        self.x += self.vx * dt
        self.y += self.vy * dt
        if self.x < -20 or self.x > largura+20 or self.y < -20 or self.y > altura+20:
            self.alive = False
            return
        for e in enemies:
            if not e.alive or e.passed:
                continue
            if e.x <= self.x <= e.x + e.W and e.y - e.H <= self.y <= e.y:
                e.hit(particles)
                self.alive = False
                return

    def draw(self):
        if not self.alive:
            return
        length = 20
        tip_x = self.x + math.cos(self.ang) * length
        tip_y = self.y + math.sin(self.ang) * length
        tail_x = self.x - math.cos(self.ang) * 6
        tail_y = self.y - math.sin(self.ang) * 6
        dda_largura(tela, int(tail_x), int(tail_y), int(tip_x), int(tip_y), ARROW_COL, 3)
        midpoint_circle_filled(tela, int(tip_x), int(tip_y), 2, WHITE)

class CastleInvader:
    def __init__(self, x, y, elite=False):
        self.x     = float(x)
        self.y     = float(y)
        self.speed = 130
        self.alpha = 255
        self.elite = elite
        self.done  = False
        self.counted = False

    def update(self, dt):
        self.x    += self.speed * dt
        self.alpha -= 340 * dt
        if self.alpha <= 0:
            self.done = True

    def draw(self):
        if self.done:
            return
        cor = ENEMY_ELITE if self.elite else ENEMY_BODY
        x = int(self.x)
        y = int(self.y)
        pontos = [(x, y - 36), (x + 28, y - 36), (x + 28, y), (x, y)]
        desenhar_poligono(tela, pontos, cor)

class Enemy:
    def __init__(self, wave, tipo="guerreiro"):
        d        = CATALOGO_MONSTROS.get(tipo, CATALOGO_MONSTROS["guerreiro"])
        self.tipo      = tipo
        self.W         = d["W"]
        self.H         = d["H"]
        self.cor_corpo = d["cor_corpo"]
        self.cor_escura= d["cor_escura"]
        self.max_hp    = d["hp"]
        self.hp        = self.max_hp
        self.dano      = d["dano"]
        self.intervalo = d["intervalo"]
        self.elite     = (tipo != "guerreiro")
        self.x         = -self.W - random.randint(0, 40)
        self.y         = GROUND_Y
        self.speed     = random.uniform(0.8, 1.4) * d["velocidade"] + wave * 0.06
        self.alive     = True
        self.passed    = False
        self.flash     = 0
        self.attack_timer = 0.0
        self.anim_t    = random.uniform(0, math.pi * 2)
        self.counted = False

    def update(self, dt, enemies, bridge, particles, castle_invaders):
        if not self.alive or self.passed:
            return
        self.anim_t += dt * 8
        blocked = False
        for other in enemies:
            if other is self or not other.alive or other.passed:
                continue
            if 0 < other.x - (self.x + self.W) < 4:
                blocked = True
                break
        if bridge.wall_alive:
            if bridge.is_blocking():
                if self.x + self.W >= bridge.tip_x() - 2:
                    blocked = True
                    self.attack_timer += dt
                    if self.attack_timer >= self.intervalo:
                        self.attack_timer = 0.0
                        bridge.hp -= self.dano
                        self.flash = 4
            else:
                if self.x + self.W >= CASTLE_X:
                    blocked = True
                    self.attack_timer += dt
                    if self.attack_timer >= self.intervalo:
                        self.attack_timer = 0.0
                        bridge.hp -= self.dano
                        self.flash = 4
            if not blocked:
                self.x += self.speed * dt * 60
                self.attack_timer = 0.0
        else:
            if not blocked:
                self.x += self.speed * dt * 60
                self.attack_timer = 0.0
            if self.x >= GATE_X:
                self.alive  = False
                self.passed = True
                castle_invaders.append(CastleInvader(self.x, self.y, self.elite))
        if self.flash > 0:
            self.flash -= 1

    def hit(self, particles, bonus_dano=0):
        dano_total = 1 + bonus_dano
        self.hp -= dano_total
        self.flash = 8
        if self.hp <= 0:
            self.alive = False
            for _ in range(14):
                particles.append(Particle(self.x + self.W // 2, self.y - self.H // 2, self.cor_corpo))

    def hit_explosivo(self, particles, enemies, bonus_dano=0, raio=40):
        self.hit(particles, bonus_dano)
        cx = self.x + self.W // 2
        cy = self.y - self.H // 2
        for e in enemies:
            if e is self or not e.alive or e.passed:
                continue
            ex = e.x + e.W // 2
            ey = e.y - e.H // 2
            if math.hypot(cx - ex, cy - ey) <= raio:
                e.hit(particles, bonus_dano)

    def draw(self):
        if not self.alive or self.passed:
            return
        bx = int(self.x)
        by = int(self.y) - self.H
        col_body = self.cor_corpo
        col_dark = self.cor_escura
        if self.flash % 2 == 1:
            col_body = WHITE
            col_dark = (200, 200, 200)
        leg_off = int(math.sin(self.anim_t) * 5)
        fill_rect(tela, bx + 5,  int(self.y) - 10,           7, 12, col_dark)
        fill_rect(tela, bx + 16, int(self.y) - 10 - leg_off,  7, 12, col_dark)
        fill_rect(tela, bx, by + 10, self.W, self.H - 10, col_body)
        fill_rect(tela, bx, by + 10, self.W, 4, col_dark)
        cx_head = bx - 1 + (self.W + 2) // 2
        cy_head = by + 8
        rx_head = (self.W + 2) // 2
        ry_head = 8
        midpoint_ellipse(tela, cx_head, cy_head, rx_head, ry_head, col_dark)
        fill_rect(tela, bx - 2, by + 8, self.W + 4, 4, col_dark)
        midpoint_circle_filled(tela, bx + 8,  by + 6, 3, YELLOW)
        midpoint_circle_filled(tela, bx + 20, by + 6, 3, YELLOW)
        midpoint_circle_filled(tela, bx + 9,  by + 6, 1, BLACK)
        midpoint_circle_filled(tela, bx + 21, by + 6, 1, BLACK)
        if self.hp < self.max_hp:
            fill = int(self.W * self.hp / self.max_hp)
            fill_rect(tela, bx, by - 7, self.W, 4, RED_UI)
            fill_rect(tela, bx, by - 7, fill,   4, GREEN_UI)

class Dragon:
    W, H   = 60, 40
    MAX_HP = 20
    SPEED  = 1.8
    DANO_CASTELO = 1

    VOO_Y  = 180
    BOB_AMP   = 18
    BOB_SPEED = 2.2

    COR_CORPO  = (180,  40,  20)
    COR_ESCURA = (110,  20,  10)
    COR_ASA    = (140,  30,  15)
    COR_ASA2   = ( 80,  15,   8)
    COR_FOGO   = (255, 160,   0)

    def __init__(self):
        self.x       = float(-self.W - 20)
        self.y       = float(self.VOO_Y)
        self.alive   = True
        self.passed  = False
        self.hp      = self.MAX_HP
        self.flash   = 0
        self.anim_t  = 0.0
        self.fogo_t  = 0.0
        self.particulas_fogo = []
        self.counted = False

    def colide_flecha(self, ax, ay):
        return (self.x <= ax <= self.x + self.W and
                self.y - self.H <= ay <= self.y)

    def hit(self, particles, bonus_dano=0):
        self.hp    -= (1 + bonus_dano)
        self.flash  = 6
        if self.hp <= 0:
            self.alive = False
            for _ in range(22):
                particles.append(Particle(
                    self.x + self.W // 2,
                    self.y - self.H // 2,
                    self.COR_FOGO
                ))

    def update(self, dt, castle_hp_ref, particles):
        if not self.alive:
            return False

        self.anim_t += dt * self.BOB_SPEED * math.pi
        self.fogo_t += dt

        self.x += self.SPEED * dt * 60
        self.y = self.VOO_Y + self.BOB_AMP * math.sin(self.anim_t)

        if self.fogo_t >= 0.18:
            self.fogo_t = 0.0
            self.particulas_fogo.append(Particle(
                self.x + self.W + 4,
                self.y - self.H // 2 - 4,
                random.choice([self.COR_FOGO, (255, 80, 0), YELLOW])
            ))

        for p in self.particulas_fogo:
            p.update(dt)
        self.particulas_fogo = [p for p in self.particulas_fogo if p.life > 0]

        if self.flash > 0:
            self.flash -= 1

        if not self.passed and self.x > largura + self.W:
            self.passed = True
            self.alive  = False
            castle_hp_ref[0] -= self.DANO_CASTELO
            return True

        return False

    def draw(self):
        if not self.alive:
            return

        for p in self.particulas_fogo:
            p.draw()

        bx  = int(self.x)
        by  = int(self.y)
        
        if self.flash % 2 == 1:
            cor_pele   = (255, 255, 255)
            cor_escura = (200, 200, 200)
            cor_barriga= (240, 240, 200)
            cor_asa    = (220, 220, 220)
        else:
            cor_pele   = (170,  50,  30)
            cor_escura = (100,  25,  15)
            cor_barriga= (240, 210, 140)
            cor_asa    = (140,  40,  25)

        bat = math.sin(self.anim_t * 3.5) 
        
        cauda_pts = [
            (bx + 10, by - 14),
            (bx - 15, by - 24),
            (bx - 45, by - 22),
            (bx - 65, by - 28),
            (bx - 68, by - 18),
            (bx - 65, by - 10),
            (bx - 45, by - 12),
            (bx - 15, by -  8)
        ]
        scanline_fill(tela, cauda_pts, cor_pele)
        desenhar_poligono(tela, cauda_pts, cor_escura)
        for i in range(3):
            ex = bx - 10 - i * 18
            dda_largura(tela, ex, by - 24, ex - 4, by - 34, cor_escura, 3)

        fill_rect(tela, bx + 5, by - 4, 18, 16, cor_pele)
        desenhar_poligono(tela, [(bx+5,by-4), (bx+23,by-4), (bx+23,by+12), (bx+5,by+12)], cor_escura)
        dda_largura(tela, bx + 8, by + 12, bx + 5, by + 20, cor_escura, 3)
        dda_largura(tela, bx + 15, by + 12, bx + 15, by + 20, cor_escura, 3)

        asa_back_pts = [
            (bx + 20, by - 18),
            (bx + 10, by - 45 - int(bat * 8)), 
            (bx + 45, by - 20)
        ]
        scanline_fill(tela, asa_back_pts, (cor_asa[0]//2, cor_asa[1]//2, cor_asa[2]//2))

        wing_y = int(bat * 28)
        asa_front_pts = [
            (bx + 25, by - 20),
            (bx - 5, by - 65 - wing_y),
            (bx - 45, by - 45 - wing_y),
            (bx - 40, by - 20 - wing_y),
            (bx + 20, by - 10)
        ]
        scanline_fill(tela, asa_front_pts, cor_asa)
        desenhar_poligono(tela, asa_front_pts, cor_escura)
        
        dda_largura(tela, bx + 25, by - 20, bx - 45, by - 45 - wing_y, cor_escura, 2)
        dda_largura(tela, bx + 25, by - 20, bx - 5, by - 65 - wing_y, cor_escura, 2)

        midpoint_ellipse_filled(tela, bx + 35, by - 16, 50, 30, cor_pele)
        midpoint_ellipse_filled(tela, bx + 35, by - 10, 40, 16, cor_barriga)
        for i in range(4):
            d = 12 + i*9
            dda_largura(tela, bx + d, by - 2, bx + d, by - 12, cor_escura, 1)

        fill_rect(tela, bx + 48, by - 8, 15, 20, cor_pele)
        dda_largura(tela, bx + 50, by + 12, bx + 46, by + 20, cor_escura, 3)
        dda_largura(tela, bx + 57, by + 12, bx + 55, by + 22, cor_escura, 3)

        neck_pts = [(bx + 55, by - 25), (bx + 70, by - 35), (bx + 75, by - 20), (bx + 60, by - 15)]
        scanline_fill(tela, neck_pts, cor_pele)

        cabeca_pts = [
            (bx + 65, by - 38),
            (bx + 55, by - 52),
            (bx + 70, by - 48),
            (bx + 95, by - 44),
            (bx + 95, by - 32),
            (bx + 70, by - 28),
            (bx + 65, by - 28)
        ]
        scanline_fill(tela, cabeca_pts, cor_pele)
        desenhar_poligono(tela, cabeca_pts, cor_escura)
        
        dda_largura(tela, bx + 60, by - 50, bx + 50, by - 70, cor_escura, 4)
        dda_largura(tela, bx + 62, by - 38, bx + 55, by - 48, cor_escura, 2)
        
        dda_largura(tela, bx + 72, by - 42, bx + 82, by - 42, cor_escura, 2)
        midpoint_circle_filled(tela, bx + 78, by - 38, 4, WHITE)
        midpoint_circle_filled(tela, bx + 79, by - 38, 2, (50, 200, 50))
        
        midpoint_circle_filled(tela, bx + 92, by - 38, 2, BLACK)

        for t in range(3):
            tx = bx + 80 + t*4
            dda_largura(tela, tx, by - 32, tx, by - 28, WHITE, 1)

        fogo_out = [
            (bx + 95, by - 35),
            (bx + 135, by - 50), (bx + 160, by - 35),
            (bx + 155, by - 25), (bx + 130, by - 20),
            (bx + 95, by - 28)
        ]
        scanline_fill(tela, fogo_out, self.COR_FOGO)
        
        fogo_in = [
            (bx + 98, by - 33),
            (bx + 125, by - 42), (bx + 145, by - 32),
            (bx + 140, by - 25), (bx + 120, by - 22),
            (bx + 98, by - 29)
        ]
        scanline_fill(tela, fogo_in, YELLOW)

        hp_w = 60
        hp_x = bx + 20
        hp_y = by - 80
        fill_rect(tela, hp_x, hp_y, hp_w, 6, (30, 30, 30))
        w_atual = int(hp_w * self.hp / self.MAX_HP)
        fill_rect(tela, hp_x, hp_y, w_atual, 6, RED_UI)
        desenhar_poligono(tela, [(hp_x, hp_y), (hp_x+hp_w, hp_y), 
                                 (hp_x+hp_w, hp_y+6), (hp_x, hp_y+6)], WHITE)


class TrebuchetRock:
    RAIO   = 7
    COR    = (120, 100, 80)
    COR_B  = (70, 55, 40)

    def __init__(self, ox, oy, alvo_x, alvo_y):
        self.x     = float(ox)
        self.y     = float(oy)
        self.alive = True
        dx   = alvo_x - ox
        dy   = alvo_y - oy
        t    = max(1.0, abs(dx) / 420.0)
        grav = 500.0
        self.vx   = dx / t
        self.vy   = (dy - 0.5 * grav * t * t) / t
        self.grav = grav

    def update(self, dt, bridge, particles):
        if not self.alive:
            return
        self.vy += self.grav * dt
        self.x  += self.vx * dt
        self.y  += self.vy * dt
        if self.y >= GROUND_Y - self.RAIO:
            self.alive = False
            for _ in range(10):
                particles.append(Particle(self.x, GROUND_Y, (160, 130, 80)))
        if self.x > largura + 40 or self.x < -40:
            self.alive = False
        if self.alive and self.x >= CASTLE_X - 10:
            self.alive = False
            bridge.hp -= 15
            for _ in range(14):
                particles.append(Particle(self.x, self.y, (200, 80, 30)))

    def colide_flecha(self, ax, ay):
        return math.hypot(ax - self.x, ay - self.y) < self.RAIO + 4

    def hit(self, particles):
        self.alive = False
        for _ in range(6):
            particles.append(Particle(self.x, self.y, self.COR))

    def draw(self):
        if not self.alive:
            return
        midpoint_circle_filled(tela, int(self.x), int(self.y), self.RAIO, self.COR)
        midpoint_circle_filled(tela, int(self.x) - 2, int(self.y) - 2, 3, self.COR_B)


class Trebuchet:
    W, H   = 64, 48
    MAX_HP = 5
    SPEED  = 0.6
    FIRE_INTERVAL = 3.5
    STOP_X_FRAC   = 0.10

    COR_MADEIRA = (110,  70, 25)
    COR_ESCURA  = ( 70,  40, 12)
    COR_RODA    = ( 55,  35, 10)

    def __init__(self, wave):
        self.x        = float(-self.W - random.randint(0, 30))
        self.y        = float(GROUND_Y)
        self.alive    = True
        self.passed   = False
        self.flash    = 0
        self.hp       = self.MAX_HP
        self.max_hp   = self.MAX_HP
        self.stop_x   = CASTLE_X * self.STOP_X_FRAC
        self.parado   = False
        self.fire_t   = 1.5
        self.rocks    = []
        self.braco_ang   = 0.0
        self.lancando    = False
        self.anim_t      = 0.0
        self.speed       = random.uniform(0.5, 0.7) * self.SPEED
        self.counted = False

    def hit(self, particles, bonus_dano=0):
        self.hp    -= (1 + bonus_dano)
        self.flash  = 8
        if self.hp <= 0:
            self.alive = False
            for _ in range(16):
                particles.append(Particle(
                    self.x + self.W // 2,
                    self.y - self.H // 2,
                    self.COR_MADEIRA
                ))

    def colide_flecha(self, ax, ay):
        return (self.x <= ax <= self.x + self.W and
                self.y - self.H - 30 <= ay <= self.y)

    def update(self, dt, bridge, particles):
        if not self.alive:
            return

        if self.flash > 0:
            self.flash -= 1

        self.anim_t += dt

        if not self.parado:
            self.x += self.speed * dt * 60
            if self.x >= self.stop_x:
                self.x      = self.stop_x
                self.parado = True
            return

        self.fire_t -= dt
        if self.fire_t <= 0:
            self.fire_t    = self.FIRE_INTERVAL
            self.lancando  = True
            self.braco_ang = 0.0
            ox = self.x + self.W // 2
            oy = self.y - self.H - 35
            alvo_x = CASTLE_X - random.randint(0, 30)
            alvo_y = GROUND_Y - random.randint(60, 140)
            self.rocks.append(TrebuchetRock(ox, oy, alvo_x, alvo_y))

        if self.lancando:
            self.braco_ang += 280 * dt
            if self.braco_ang >= 180:
                self.braco_ang = 180
                self.lancando  = False

        for r in self.rocks:
            r.update(dt, bridge, particles)
        self.rocks = [r for r in self.rocks if r.alive]

    def draw(self):
        if not self.alive:
            return

        bx  = int(self.x)
        by  = int(self.y)
        col = (255, 255, 255) if self.flash % 2 == 1 else self.COR_MADEIRA
        esc = (200, 200, 200) if self.flash % 2 == 1 else self.COR_ESCURA
        rod = (180, 180, 180) if self.flash % 2 == 1 else self.COR_RODA

        for rx in (bx + 10, bx + self.W - 14):
            raio_roda = 10
            midpoint_circle_filled(tela, rx, by - raio_roda, raio_roda, rod)
            for i in range(4):
                ang = self.anim_t * 2 + i * math.pi / 2
                m = identidade()
                m = multiplica_matrizes(rotacao(ang), m)
                m = multiplica_matrizes(translacao(rx, by - raio_roda), m)
                p0 = aplica_transformacao(m, [(0, 0)])[0]
                p1 = aplica_transformacao(m, [(0, raio_roda - 2)])[0]
                bresenham(tela, int(p0[0]), int(p0[1]), int(p1[0]), int(p1[1]), esc)

        base_pts = [
            (bx, by - 8), (bx + self.W, by - 8),
            (bx + self.W, by - 18), (bx, by - 18)
        ]
        scanline_fill(tela, base_pts, col)
        desenhar_poligono(tela, base_pts, esc)

        torre_pts = [
            (bx + 24, by - 18), (bx + 40, by - 18),
            (bx + 40, by - 50), (bx + 24, by - 50)
        ]
        scanline_fill(tela, torre_pts, col)
        desenhar_poligono(tela, torre_pts, esc)

        pivo_x = bx + 32
        pivo_y = by - 50
        ang_rad = math.radians(-(self.braco_ang))

        comprimento_longo = 36
        comprimento_curto = 14

        m_braco = identidade()
        m_braco = multiplica_matrizes(rotacao(ang_rad), m_braco)
        m_braco = multiplica_matrizes(translacao(pivo_x, pivo_y), m_braco)

        p_ponta  = aplica_transformacao(m_braco, [(comprimento_longo, 0)])[0]
        p_contra = aplica_transformacao(m_braco, [(-comprimento_curto, 0)])[0]

        dda_largura(tela,
                    int(p_contra[0]), int(p_contra[1]),
                    int(p_ponta[0]),  int(p_ponta[1]),
                    col, largura=4)

        midpoint_circle_filled(tela, int(p_contra[0]), int(p_contra[1]), 7, esc)

        if not self.lancando and self.braco_ang < 10:
            midpoint_circle_filled(tela, int(p_ponta[0]), int(p_ponta[1]), 5, (120, 100, 80))

        funda_y = int(p_ponta[1]) + 14
        bresenham(tela, int(p_ponta[0]), int(p_ponta[1]),
                  int(p_ponta[0]), funda_y, esc)

        for r in self.rocks:
            r.draw()

        hp_w = self.W
        hp_x = bx
        hp_y = by - self.H - 36
        fill_rect(tela, hp_x, hp_y, hp_w, 5, (40, 40, 40))
        fill_rect(tela, hp_x, hp_y,
                  int(hp_w * self.hp / self.max_hp), 5, ORANGE_UI)
        pts_b = [(hp_x, hp_y), (hp_x+hp_w, hp_y),
                 (hp_x+hp_w, hp_y+5), (hp_x, hp_y+5)]
        desenhar_poligono(tela, pts_b, WHITE)


class Bridge:
    MAX_HP     = 100
    FALL_SPEED = 140
    RISE_SPEED = 80
    COOLDOWN   = 3.5
    COOLDOWN_BASE = 3.5

    def __init__(self):
        self.angle      = 90.0
        self.phase      = "up"
        self.cooldown   = 0.0
        self.hp         = self.MAX_HP
        self.wall_alive = True
        self.shake      = 0

    def is_blocking(self):
        return self.angle > 5.0

    def tip_x(self):
        return PIVOT_X - BRIDGE_LEN * math.cos(math.radians(self.angle))

    def can_activate(self):
        return self.phase == "up" and self.cooldown <= 0

    def activate(self, enemies, particles):
        if not self.wall_alive or not self.can_activate():
            return
        self.phase = "falling"
        for e in enemies:
            if not e.alive or e.passed:
                continue
            if BRIDGE_CRUSH_LEFT <= e.x + e.W and e.x <= PIVOT_X:
                e.hit(particles,bonus_dano=100)
        self.shake = 10

    def update(self, dt):
        if self.cooldown > 0:
            self.cooldown -= dt
        if self.hp <= 0:
            self.wall_alive = False
        if self.phase == "falling":
            self.angle -= self.FALL_SPEED * dt
            if self.angle <= 0:
                self.angle = 0
                self.phase = "rising"
                self.shake = 14
        elif self.phase == "rising":
            self.angle += self.RISE_SPEED * dt
            if self.angle >= 90:
                self.angle    = 90
                self.phase    = "up"
                self.cooldown = self.COOLDOWN
        if self.shake > 0:
            self.shake -= 1

    def draw(self):
        if not self.wall_alive:
            return
        rad = math.radians(self.angle)
        dx  = -math.cos(rad)
        dy  = -math.sin(rad)
        tip_x = PIVOT_X + dx * BRIDGE_LEN
        tip_y = PIVOT_Y + dy * BRIDGE_LEN
        half  = BRIDGE_THICK / 2
        px = -dy * half
        py =  dx * half
        pts = [
            (int(PIVOT_X+px), int(PIVOT_Y+py)),
            (int(PIVOT_X-px), int(PIVOT_Y-py)),
            (int(tip_x-px),   int(tip_y-py)),
            (int(tip_x+px),   int(tip_y+py)),
        ]
        cores_ponte = [
            BRIDGE_COL,
            BRIDGE_COL,
            (70, 45, 10),
            (70, 45, 10),
        ]
        scanline_gradient(tela, pts, cores_ponte)
        desenhar_poligono(tela, pts, BRIDGE_EDGE)
        desenhar_poligono_largura(tela, pts, BRIDGE_EDGE, 2)
        for i in range(1, 5):
            t  = i / 5
            mx = PIVOT_X + dx * BRIDGE_LEN * t
            my = PIVOT_Y + dy * BRIDGE_LEN * t
            dda_largura(tela, int(mx+px*0.9), int(my+py*0.9), int(mx-px*0.9), int(my-py*0.9), BRIDGE_EDGE, 2)

    def draw_hp_bar(self, x, y, w, h):
        pct = max(0, self.hp / self.MAX_HP)
        col = GREEN_UI if pct > 0.5 else ORANGE_UI if pct > 0.25 else RED_UI
        fill_rect(tela, x, y, w, h, (40, 40, 40))
        if pct > 0:
            fill_rect(tela, x, y, int(w * pct), h, col)
        pts = [(x, y), (x+w, y), (x+w, y+h), (x, y+h)]
        desenhar_poligono(tela, pts, WHITE)

class AutoArcher:
    def __init__(self):
        self.x = CASTLE_X + 30
        self.y = CASTLE_Y - 10

    def draw(self):
        ax, ay = int(self.x), int(self.y)
        pontos = [(ax-8, ay-9), (ax-8 + 16, ay-9), (ax-8 + 16, ay-9 + 20), (ax-8, ay-9 + 20)]
        scanline_fill(tela, pontos, ARCHER_COL)
        midpoint_circle_filled(tela, ax, ay-18, 9, ARCHER_COL)
        draw_arc(tela, ax - 10, ay - 10, 10, 18, 120, 240, (160, 120, 40))
        x_top = int((ax - 10) + 10 * math.cos(math.radians(120)))
        y_top = int((ay - 10) - 18 * math.sin(math.radians(120)))
        x_bot = int((ax - 10) + 10 * math.cos(math.radians(240)))
        y_bot = int((ay - 10) - 18 * math.sin(math.radians(240)))
        bresenham(tela, x_top, y_top, x_bot, y_bot, (160, 120, 40))

ground_surf = pygame.Surface((largura, altura - GROUND_Y))
GRASS_HEIGHT = 12
for i in range(GRASS_HEIGHT):
    t = i / GRASS_HEIGHT
    r  = int(GRASS_COL[0] + (GRASS_COL[0] - GRASS_COL[0]) * t)
    gv = int(GRASS_COL[1] + (GRASS_COL[1] - GRASS_COL[1]) * t)
    b  = int(GRASS_COL[2] + (GRASS_COL[2] - GRASS_COL[2]) * t)
    dda(ground_surf, 0, i, largura, i, (r, gv, b))
ground_h = (altura - GROUND_Y) - GRASS_HEIGHT
for i in range(ground_h):
    t = i / max(ground_h - 1, 1)
    r  = int(GROUND_COL[0] + (GROUND_COL[0] - GROUND_COL[0]) * t)
    gv = int(GROUND_COL[1] + (GROUND_COL[1] - GROUND_COL[1]) * t)
    b  = int(GROUND_COL[2] + (GROUND_COL[2] - GROUND_COL[2]) * t)
    dda(ground_surf, 0, GRASS_HEIGHT + i, largura, GRASS_HEIGHT + i, (r, gv, b))

ground_tex_surf = pygame.Surface((largura, altura - GROUND_Y))
GRASS_HEIGHT = 12

ground_h = (altura - GROUND_Y) - GRASS_HEIGHT
_ground_altura  = altura - GROUND_Y
_pontos_ground  = [
    (0,      0),
    (largura, 0),
    (largura, _ground_altura),
    (0,       _ground_altura),
]
_uvs_ground = [
    (0.0, 0.0),
    (1.0, 0.0),
    (1.0, 1.0),
    (0.0, 1.0),
]
scanline_texture(ground_tex_surf, _pontos_ground, _uvs_ground, textura)
for i in range(GRASS_HEIGHT):
    t = i / GRASS_HEIGHT
    r  = int(GRASS_COL[0] + (GRASS_COL[0] - GRASS_COL[0]) * t)
    gv = int(GRASS_COL[1] + (GRASS_COL[1] - GRASS_COL[1]) * t)
    b  = int(GRASS_COL[2] + (GRASS_COL[2] - GRASS_COL[2]) * t)
    dda(ground_tex_surf, 0, i, largura, i, (r, gv, b))

def draw_ground(shake_off):
    ox, oy = shake_off
    tela.blit(ground_tex_surf, (ox, GROUND_Y + oy))

def build_castle_surf(bridge, castle_hp):
    surf = pygame.Surface((largura, altura), pygame.SRCALPHA)
    cx = CASTLE_X
    cy = CASTLE_Y
    wall_col = CASTLE_MID if bridge.wall_alive else (60, 50, 65)

    parede_pts = [(cx, cy), (cx + CASTLE_W, cy),
                  (cx + CASTLE_W, cy + CASTLE_H + 80), (cx, cy + CASTLE_H + 80)]
    cor_topo  = wall_col
    cor_base  = (max(0, wall_col[0]-30), max(0, wall_col[1]-30), max(0, wall_col[2]-30))
    cores_parede = [cor_topo, cor_topo, cor_base, cor_base]
    scanline_gradient(surf, parede_pts, cores_parede)

    for row in range(0, CASTLE_H + 80, 20):
        for col in range(0, CASTLE_W, 40):
            shift = 20 if (row // 20) % 2 else 0
            draw_rect_outline(surf, cx + col + shift, cy + row, 38, 18, CASTLE_LIGHT)
    for i in range(0, CASTLE_W, 30):
        fill_rect(surf, cx + i, cy - 30, 18, 30, CASTLE_DARK)
    tw, th = 70, 260
    tx = cx + CASTLE_W - tw
    fill_rect(surf, tx, cy - 40, tw, th, CASTLE_DARK)
    for i in range(0, tw, 25):
        fill_rect(surf, tx + i, cy - 65, 18, 28, CASTLE_MID)
    fill_rect(surf, tx + 18, cy + 30, 22, 36, (10, 10, 30))
    draw_rect_outline(surf, tx + 18, cy + 30, 22, 36, CASTLE_LIGHT)
    gx = GATE_X
    gy = GATE_TOP_Y
    fill_rect(surf, gx, gy, GATE_W, GATE_H, (10, 10, 20))
    arc_cx = gx - 2 + (GATE_W + 4) // 2
    arc_cy = gy - 20 + 20
    arc_rx = (GATE_W + 4) // 2
    arc_ry = 20
    draw_arc(surf, arc_cx, arc_cy, arc_rx, arc_ry, 0, 180, CASTLE_LIGHT)
    fx = cx + CASTLE_W - tw + 35
    fy = cy - 80
    dda_largura(surf, fx, fy, fx, fy - 40, CASTLE_LIGHT, largura=2)
    flag_col = RED_UI if castle_hp > 1 else ORANGE_UI if castle_hp == 1 else (80, 80, 80)
    flag_pontos = [(fx, fy - 40), (fx + 22, fy - 32), (fx, fy - 24)]
    flag_uvs = [(0, 0), (1, 0.5), (0, 1)]
    tex_colorizada = textura1.copy()
    r_mul, g_mul, b_mul = flag_col[:3]
    for y in range(tex_colorizada.get_height()):
        for x in range(tex_colorizada.get_width()):

            r, g, b, a = tex_colorizada.get_at((x, y))

            r = (r * r_mul) // 255
            g = (g * g_mul) // 255
            b = (b * b_mul) // 255

            tex_colorizada.set_at((x, y), (r, g, b, a))
    scanline_texture(surf, flag_pontos, flag_uvs, tex_colorizada)
    if not bridge.wall_alive:
        for cx2, cy2 in [(cx + 15, cy + 20), (cx + 35, cy + 60), (cx + 50, cy + 30)]:
            dda_largura(surf, cx2, cy2, cx2 + 10, cy2 + 20, CASTLE_DARK, largura=2)
            dda_largura(surf, cx2, cy2, cx2 - 5,  cy2 + 15, CASTLE_DARK, largura=2)
    return surf

def draw_castle(shake_off, castle_surf):
    tela.blit(castle_surf, shake_off)


def draw_hud(bridge, wave, kills, total_waves, castle_hp, g=None):
    fill_rect(tela, 0, 0, largura, 52, (10, 10, 20))
    dda_largura(tela, 0, 52, largura, 52, (80, 70, 100), largura=1)
    if bridge.wall_alive:
        tela.blit(FONT_SM.render("PORTÃO HP", True, (180, 160, 200)), (14, 8))
        bridge.draw_hp_bar(14, 28, 200, 16)
        tela.blit(FONT_SM.render(str(max(0, bridge.hp)), True, WHITE), (222, 26))
    else:
        tela.blit(FONT_SM.render("PORTÃO DESTRUÍDO", True, RED_UI), (14, 16))
    wt = FONT_MD.render(f"ONDA  {wave} ", True, YELLOW)
    tela.blit(wt, (largura // 2 - wt.get_width() // 2, 12))
    tela.blit(FONT_SM.render(f"Abatidos: {kills}", True, (180, 220, 180)), (largura // 2 + 120, 10))
    tela.blit(FONT_SM.render("CASTELO", True, (180, 160, 200)), (largura - 160, 8))
    for i in range(3):
        hx = largura - 160 + i * 24
        hy = 28
        col = RED_UI if i < castle_hp else (60, 40, 40)
        losango = [(hx + 9, hy), (hx + 18, hy + 9), (hx + 9, hy + 18), (hx, hy + 9)]
        scanline_fill(tela, losango, col)
        if i < castle_hp:
            desenhar_poligono(tela, losango, WHITE)
    if bridge.cooldown > 0:
        txt = FONT_SM.render(f"[ESPAÇO]  recarga: {bridge.cooldown:.1f}s", True, ORANGE_UI)
    elif bridge.phase in ("falling", "rising"):
        txt = FONT_SM.render("[ESPAÇO]  Portão em movimento...", True, (200, 200, 100))
    elif not bridge.wall_alive:
        txt = FONT_SM.render("Portão quebrado", True, RED_UI)
    else:
        txt = FONT_SM.render("[ESPAÇO]  PRONTO!", True, GREEN_UI)
    tela.blit(txt, (14, altura - 36))
    tela.blit(FONT_SM.render("[CLIQUE ESQ]  atirar flecha", True, (180, 200, 255)), (280, altura - 36))

    if g:
        icones_ativos = []
        if g.get("bonus_dano", 0) > 0:
            icones_ativos.append((f"+{g['bonus_dano']} dano", (220, 140, 30), "flecha"))
        if g.get("bonus_cd_fator", 1.0) < 1.0:
            pct = int((1.0 - g["bonus_cd_fator"]) * 100)
            icones_ativos.append((f"-{pct}%Flecha", (40, 180, 220), "relogio"))
        if g.get("vendaval"):
            icones_ativos.append(("vendaval", (180, 80, 200), "vendaval"))
        if g["bridge"].COOLDOWN < g["bridge"].COOLDOWN_BASE:
            pct = int(
                (1.0 - (
                    g["bridge"].COOLDOWN /
                    g["bridge"].COOLDOWN_BASE
                )) * 100
            )
            icones_ativos.append(
                (f"-{pct}%Portão", (80, 220, 255), "escudo")
            )    

        yi = altura - 24 
        xi = (largura // 2) + 20

        for txt_icone, cor_ic, tipo_ic in icones_ativos:
            fill_rect(tela, xi, yi, 80, 18, (20, 15, 35))
            desenhar_poligono_largura(tela,
                [(xi, yi), (xi+80, yi), (xi+80, yi+18), (xi, yi+18)], cor_ic, 1)
            t_ic = FONT_SM.render(txt_icone, True, cor_ic)
            tela.blit(t_ic, (xi + 40 - t_ic.get_width()//2, yi - 3))
            xi += 86

def draw_crosshair(mx, my):
    midpoint_circle(tela, mx, my, 10, CURSOR_COL)
    dda_largura(tela, mx - 14, my,  mx - 6,  my,  CURSOR_COL, largura=2)
    dda_largura(tela, mx + 6,  my,  mx + 14, my,  CURSOR_COL, largura=2)
    dda_largura(tela, mx, my - 14,  mx, my - 6,   CURSOR_COL, largura=2)
    dda_largura(tela, mx, my + 6,   mx, my + 14,  CURSOR_COL, largura=2)

def draw_message(text, sub, color):
    overlay = pygame.Surface((largura, altura), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    tela.blit(overlay, (0, 0))
    big   = FONT_XL.render(text, True, color)
    small = FONT_MD.render(sub,  True, WHITE)
    hint  = FONT_SM.render("Pressione  R  para reiniciar", True, (180, 180, 180))
    tela.blit(big,   (largura // 2 - big.get_width() // 2,   altura // 2 - 80))
    tela.blit(small, (largura // 2 - small.get_width() // 2, altura // 2 + 10))
    tela.blit(hint,  (largura // 2 - hint.get_width() // 2,  altura // 2 + 60))

CATALOGO_MONSTROS = {
    "guerreiro": dict(
        cor_corpo  = (200,  50,  40),
        cor_escura = (140,  25,  20),
        hp         = 1,
        velocidade = 1.0,
        dano       = 8,
        intervalo  = 0.8,
        onda_min   = 1,
        chance     = 1.0,
        W=28, H=36,
    ),
    "elite": dict(
        cor_corpo  = (180,  80, 200),
        cor_escura = (120,  30, 160),
        hp         = 3,
        velocidade = 1.2,
        dano       = 18,
        intervalo  = 0.5,
        onda_min   = 4,
        chance     = 0.25,
        W=28, H=36,
    ),
}

ONDAS_TRABUCO = {1, 5, 7, 9, 10}

def _sortear_tipo_monstro(wave):
    candidatos = [
        (nome, d) for nome, d in CATALOGO_MONSTROS.items()
        if wave >= d["onda_min"]
    ]
    candidatos.sort(key=lambda x: x[1]["chance"])
    for nome, d in candidatos:
        if random.random() < d["chance"]:
            return nome
    return "guerreiro"

TOTAL_WAVES     = 10000

class WaveManager:
    def __init__(self):
        self.wave      = 1
        self.spawned   = 0
        self.spawn_t   = 0.0
        self.between_t = 0.0
        self.waiting   = False
        self.card_pendente = False

    @property
    def size(self):
        wave = max(1, self.wave)
        return wave * 2 + 4

    @property
    def interval(self):
        return 2.2 * (0.9 ** (self.wave - 1))

    def update(self, dt, enemies, particles, dragons=None, trebuchets=None):
        if dragons is None:
            dragons = []
        if trebuchets is None:
            trebuchets = []
        if self.waiting:
            self.between_t += dt
            if self.between_t >= 3.5:
                self.waiting   = False
                self.between_t = 0.0
                self.spawned   = 0
                self.spawn_t   = 0.0
            return False
        self.spawn_t += dt
        if self.spawned < self.size and self.spawn_t >= self.interval:
            self.spawn_t = 0.0
            self.spawned += 1
            if self.wave % 10 == 0 and self.spawned == 1:
                quantidade = self.wave // 10
                for _ in range(quantidade):
                    dragons.append(Dragon())
            if self.wave % 5 == 0 and self.spawned == 1:
                quantidade = self.wave // 5
                for _ in range(quantidade):
                    trebuchets.append(Trebuchet(self.wave))
            tipo = _sortear_tipo_monstro(self.wave)
            enemies.append(Enemy(self.wave, tipo))
        alive         = [e for e in enemies if e.alive and not e.passed]
        alive_dragons = [d for d in dragons if d.alive]
        alive_trebs   = [t for t in trebuchets if t.alive]
        if self.spawned >= self.size and not alive and not alive_dragons and not alive_trebs:
            if self.wave >= TOTAL_WAVES:
                return True
            self.wave   += 1
            self.waiting = True
            self.card_pendente = True
        return False

def criar_logger_fps(intervalo=1000):
    timer = 0
    def atualizar(clock):
        nonlocal timer
        timer += clock.get_time()
        if timer >= intervalo:
            print(f"FPS: {int(clock.get_fps())}")
            timer = 0
    return atualizar

fps_log = criar_logger_fps()

sky_surf = pygame.Surface((largura, altura))
for i in range(altura):
    t  = i / altura
    r  = int(SKY_TOP[0] + (SKY_BOT[0] - SKY_TOP[0]) * t)
    gv = int(SKY_TOP[1] + (SKY_BOT[1] - SKY_TOP[1]) * t)
    b  = int(SKY_TOP[2] + (SKY_BOT[2] - SKY_TOP[2]) * t)
    dda(sky_surf, 0, i, largura, i, (r, gv, b))

def draw_sky():
    tela.blit(sky_surf, (0, 0))

leaderboard = []

def leaderboard_add(kills):
    leaderboard.append(kills)
    leaderboard.sort(reverse=True)
    while len(leaderboard) > 5:
        leaderboard.pop()

def _pontos_mini_castelo(cx, cy, s):
    base_parede = [
        (-50, 25), (50, 25), (50, -25),
        (50, -35), (35, -35), (35, -25),
        (20, -25), (20, -35), (5, -35), (5, -25),
        (-10, -25), (-10, -35), (-25, -35), (-25, -25),
        (-40, -25), (-40, -35), (-50, -35), (-50, -25)
    ]
    base_torre = [
        (15, 25), (50, 25), (50, -65),
        (50, -75), (40, -75), (40, -65),
        (25, -65), (25, -75), (15, -75), (15, -65),
        (15, 25)
    ]
    base_portao = [(-12, 25), (12, 25), (12, 5), (0, -10), (-12, 5)]
    base_haste = [(32, -75), (32, -95)]
    base_bandeira = [(32, -95), (50, -87), (32, -79)]

    def transformar(pontos):
        m = identidade()
        m = multiplica_matrizes(escala(s, s), m)
        m = multiplica_matrizes(translacao(cx, cy), m)
        return [(int(x), int(y)) for x, y in aplica_transformacao(m, pontos)]

    return {
        "parede": transformar(base_parede),
        "torre": transformar(base_torre),
        "portao": transformar(base_portao),
        "haste": transformar(base_haste),
        "bandeira": transformar(base_bandeira)
    }

def _flecha_pontos(cx, cy, s, theta):
    base = [(12, 0),(0, -8),(0, -3),(-12,-3),(-12, 3),(0, 3),(0, 8)]
    m = identidade()
    m = multiplica_matrizes(escala(s, s), m)
    m = multiplica_matrizes(rotacao(theta), m)
    m = multiplica_matrizes(translacao(cx, cy), m)
    return [(int(x), int(y)) for x, y in aplica_transformacao(m, base)]

def _losango_pontos(cx, cy, rx, ry, theta):
    base = [(0,-ry),(rx,0),(0,ry),(-rx,0)]
    m = identidade()
    m = multiplica_matrizes(rotacao(theta), m)
    m = multiplica_matrizes(translacao(cx, cy), m)
    return [(int(x), int(y)) for x, y in aplica_transformacao(m, base)]

def _botao(cx, cy, w, h, cor, borda):
    x, y = cx - w//2, cy - h//2
    fill_rect(tela, x+3, y+3, w, h, (8, 6, 12))
    fill_rect(tela, x, y, w, h, cor)
    desenhar_poligono_largura(tela, [(x,y),(x+w,y),(x+w,y+h),(x,y+h)], borda, 2)

def _hover(cx, cy, w, h, mx, my):
    return (cx-w//2) <= mx <= (cx+w//2) and (cy-h//2) <= my <= (cy+h//2)

def menu_principal(leaderboard):
    FONT_TITULO = pygame.font.SysFont("segoeui", 68, bold=True)
    FONT_BTN    = pygame.font.SysFont("segoeui", 26, bold=True)
    FONT_LB_TIT = pygame.font.SysFont("segoeui", 30, bold=True)
    FONT_LB_ROW = pygame.font.SysFont("segoeui", 22)

    estrelas = [(random.randint(0, largura), random.randint(10, altura//2 - 20),
                 random.randint(1, 2), random.uniform(0, math.pi*2)) for _ in range(55)]

    tempo = 0.0
    estado = "menu"

    BY_START = 310
    BY_LB    = 385
    BY_SAIR  = 460
    BW, BH   = 260, 52

    BY_VOLTAR = 470
    BW_V, BH_V = 220, 48

    while True:
        dt = min(clock.tick(60) / 1000.0, 0.05)
        tempo += dt
        mx, my = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if estado == "leaderboard":
                        estado = "menu"
                    else:
                        pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if estado == "menu":
                    if _hover(largura//2, BY_START, BW, BH, mx, my):
                        return "start"
                    if _hover(largura//2, BY_LB,    BW, BH, mx, my):
                        estado = "leaderboard"
                    if _hover(largura//2, BY_SAIR,  BW, BH, mx, my):
                        pygame.quit(); sys.exit()
                else:
                    if _hover(largura//2, BY_VOLTAR, BW_V, BH_V, mx, my):
                        estado = "menu"

        draw_sky()
        for (sx, sy, sr, fase) in estrelas:
            b = int(130 + 80 * math.sin(tempo * 1.1 + fase))
            midpoint_circle_filled(tela, sx, sy, sr, (b, b, b))
        draw_ground((0, 0))

        pulso = 1.0 + 0.04 * math.sin(tempo * 1.8)
        partes = _pontos_mini_castelo(largura // 2, 190, pulso)
        scanline_fill(tela, partes["parede"], CASTLE_MID)
        desenhar_poligono(tela, partes["parede"], CASTLE_LIGHT)
        scanline_fill(tela, partes["torre"], CASTLE_DARK)
        desenhar_poligono(tela, partes["torre"], CASTLE_LIGHT)
        scanline_fill(tela, partes["portao"], (10, 10, 20))
        desenhar_poligono(tela, partes["portao"], CASTLE_LIGHT)
        cor_bandeira = RED_UI
        if len(partes["haste"]) >= 2:
            p1, p2 = partes["haste"][0], partes["haste"][1]
            dda_largura(tela, p1[0], p1[1], p2[0], p2[1], CASTLE_LIGHT, largura=2)
        scanline_fill(tela, partes["bandeira"], cor_bandeira)

        for sinal in (-1, 1):
            cx_l = largura // 2 + sinal * 140
            cy_l = 190
            theta_l = tempo * 1.2 * sinal
            pts_l = _losango_pontos(cx_l, cy_l, 12, 18, theta_l)
            scanline_fill(tela, pts_l, (90, 65, 110))
            desenhar_poligono(tela, pts_l, CASTLE_LIGHT)

        for i, sinal in enumerate((-1, 1)):
            oy_f = int(6 * math.sin(tempo * 2.0 + i * math.pi))
            s_f  = 1.1 + 0.15 * math.sin(tempo * 2.5 + i)
            cx_f = largura // 2 + sinal * 155
            cy_f = 365 + oy_f
            ang_f = math.pi * (0 if sinal > 0 else 1)
            pts_f = _flecha_pontos(cx_f, cy_f, s_f, ang_f)
            col_f = ORANGE_UI if _hover(largura//2, BY_START, BW, BH, mx, my) else (100, 80, 50)
            scanline_fill(tela, pts_f, col_f)
            desenhar_poligono(tela, pts_f, (200, 160, 80))

        for sinal in (-1, 1):
            dy = int(18 * math.sin(tempo * 1.5 + sinal))
            fator_escala = 1.0 + 0.25 * math.sin(tempo * 2.2)
            raio_med = 24 * fator_escala
            angulo_med = tempo * 0.8
            mx_med = largura//2 + sinal * 220
            my_med = 300 + dy
            pts_med = []
            for i in range(8):
                a = angulo_med + i * (math.pi / 4)
                px = int(mx_med + raio_med * math.cos(a))
                py = int(my_med + raio_med * math.sin(a))
                pts_med.append((px, py))
            scanline_fill(tela, pts_med, (45, 35, 30))
            desenhar_poligono(tela, pts_med, (180, 150, 90))

        px, pw, ph = largura//2 - 155, 310, 225
        py_painel  = BY_START - BH//2 - 16
        painel = pygame.Surface((pw, ph), pygame.SRCALPHA)
        pontospainel = [
            (0, 0),
            (pw - 1, 0),
            (pw - 1, ph - 1),
            (0, ph - 1)
        ]
        scanline_fill(painel, pontospainel, (8, 6, 18, 210))
        tela.blit(painel, (px, py_painel))
        desenhar_poligono_largura(tela,
            [(px,py_painel),(px+pw,py_painel),(px+pw,py_painel+ph),(px,py_painel+ph)],
            (70, 60, 85), 2)

        if estado == "menu":
            titulo = FONT_TITULO.render("CASTELO", True, YELLOW)
            tela.blit(titulo, (largura//2 - titulo.get_width()//2, 140))

            h_s  = _hover(largura//2, BY_START, BW, BH, mx, my)
            h_lb = _hover(largura//2, BY_LB,    BW, BH, mx, my)
            h_q  = _hover(largura//2, BY_SAIR,  BW, BH, mx, my)

            _botao(largura//2, BY_START, BW, BH,
                   (35,110,50) if h_s else (22,70,32),
                   YELLOW if h_s else (60,130,70))
            ts = FONT_BTN.render("INICIAR", True, WHITE)
            tela.blit(ts, (largura//2 - ts.get_width()//2, BY_START - ts.get_height()//2))

            _botao(largura//2, BY_LB, BW, BH,
                   (40,55,120) if h_lb else (25,35,80),
                   YELLOW if h_lb else (70,90,160))
            tlb = FONT_BTN.render("RECORDES", True, WHITE)
            tela.blit(tlb, (largura//2 - tlb.get_width()//2, BY_LB - tlb.get_height()//2))

            _botao(largura//2, BY_SAIR, BW, BH,
                   (130,35,35) if h_q else (80,22,22),
                   YELLOW if h_q else (160,60,60))
            tq = FONT_BTN.render("SAIR", True, WHITE)
            tela.blit(tq, (largura//2 - tq.get_width()//2, BY_SAIR - tq.get_height()//2))

        else:
            lbpx, lbpw, lbph = largura//2 - 190, 380, 380
            lbpy = 80
            lb_surf = pygame.Surface((lbpw, lbph), pygame.SRCALPHA)
            pontoslb = [
                (0, 0),
                (lbpw - 1, 0),
                (lbpw - 1, lbph - 1),
                (0, lbph - 1)
            ]
            scanline_fill(lb_surf, pontoslb, (8, 6, 18, 220))
            tela.blit(lb_surf, (lbpx, lbpy))
            desenhar_poligono_largura(tela,
                [(lbpx,lbpy),(lbpx+lbpw,lbpy),(lbpx+lbpw,lbpy+lbph),(lbpx,lbpy+lbph)],
                (140, 110, 50), 2)

            ang_lb = tempo * 1.4
            pts_lb_deco = _losango_pontos(largura//2, lbpy + 28, 16, 16, ang_lb)
            scanline_fill(tela, pts_lb_deco, YELLOW)
            desenhar_poligono(tela, pts_lb_deco, ORANGE_UI)

            tit_lb = FONT_LB_TIT.render("RECORDES", True, YELLOW)
            tela.blit(tit_lb, (largura//2 - tit_lb.get_width()//2, lbpy + 46))

            dda_largura(tela, lbpx+20, lbpy+84, lbpx+lbpw-20, lbpy+84, (120,90,40), largura=2)

            if not leaderboard:
                nm = FONT_LB_ROW.render("Nenhum recorde ainda.", True, (170, 150, 190))
                tela.blit(nm, (largura//2 - nm.get_width()//2, lbpy + 170))
            else:
                cores_pos = [YELLOW, (192,192,192), (205,127,50), WHITE, WHITE]
                for idx, kills in enumerate(leaderboard):
                    yl = lbpy + 100 + idx * 52
                    if idx < 3:
                        ang_m = tempo * (0.7 + idx * 0.25)
                        pts_m = _losango_pontos(lbpx + 38, yl + 10, 11, 11, ang_m)
                        scanline_fill(tela, pts_m, cores_pos[idx])
                        desenhar_poligono(tela, pts_m, (50, 40, 20))
                    col_pos = cores_pos[idx]
                    t_pos   = FONT_LB_ROW.render(f"{idx+1}.", True, col_pos)
                    t_kills = FONT_LB_ROW.render(f"{kills} inimigos abatidos", True, WHITE)
                    tela.blit(t_pos,   (lbpx + 60,  yl))
                    tela.blit(t_kills, (lbpx + 100, yl))

            dda_largura(tela, lbpx+20, lbpy+lbph-60, lbpx+lbpw-20, lbpy+lbph-60, (120,90,40), largura=2)

            h_v = _hover(largura//2, BY_VOLTAR, BW_V, BH_V, mx, my)
            _botao(largura//2, BY_VOLTAR, BW_V, BH_V,
                   (40,35,80) if h_v else (25,20,55),
                   YELLOW if h_v else (90,80,130))
            tv = FONT_BTN.render("VOLTAR", True, WHITE)
            tela.blit(tv, (largura//2 - tv.get_width()//2, BY_VOLTAR - tv.get_height()//2))

        draw_crosshair(mx, my)
        pygame.display.flip()

def main():
    def new_game():
        return {
            "bridge"         : Bridge(),
            "enemies"        : [],
            "particles"      : [],
            "castle_invaders": [],
            "player_arrows"  : [],
            "dragons"        : [],
            "trebuchets"     : [],
            "auto_archer"    : AutoArcher(),
            "wave_mgr"       : WaveManager(),
            "kills"          : 0,
            "castle_hp"      : 3,
            "state"          : "playing",
            "shake"          : 0,
            "arrow_cd"       : 0.0,
            "prev_wall_alive": True,
            "bonus_dano"     : 0,
            "bonus_cd_fator" : 1.0,
            "vendaval"       : False,
        }

    pygame.mouse.set_visible(False)
    animacao_abertura()

    pygame.mouse.set_visible(True)
    menu_principal(leaderboard)

    pygame.mouse.set_visible(False)
    g = new_game()
    castle_surf = build_castle_surf(g["bridge"], g["castle_hp"])
    ARCHER_ORIGIN = (CASTLE_X + 30, CASTLE_Y - 10)

    cena_surf = pygame.Surface((largura, altura))
    cena_surf.blit(sky_surf, (0, 0))
    cena_surf.blit(ground_tex_surf, (0, GROUND_Y))
    cena_surf.blit(castle_surf, (0, 0))
    animacao_zoom_inicio(cena_surf)

    running = True
    while running:
        fps_log(clock)
        dt = min(clock.tick(60) / 1000.0, 0.05)
        mx, my = pygame.mouse.get_pos()

        wm = g["wave_mgr"]
        if g["state"] == "playing" and wm.card_pendente:
            wm.card_pendente = False
            fundo_snap = tela.copy()
            cards_sorteados = sortear_cards(3, excluir_ids=((["vendaval"] if g["vendaval"] else [])))
            pygame.mouse.set_visible(True)
            tela_de_cards(cards_sorteados, g, fundo_snap)
            pygame.mouse.set_visible(False)
            castle_surf = build_castle_surf(g["bridge"], g["castle_hp"])

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_SPACE and g["state"] == "playing":
                    g["bridge"].activate(g["enemies"], g["particles"])
                if event.key == pygame.K_r and g["state"] != "playing":
                    pygame.mouse.set_visible(True)
                    menu_principal(leaderboard)
                    pygame.mouse.set_visible(False)
                    g = new_game()
                    castle_surf = build_castle_surf(g["bridge"], g["castle_hp"])
                    cena_surf2 = pygame.Surface((largura, altura))
                    cena_surf2.blit(sky_surf, (0, 0))
                    cena_surf2.blit(ground_tex_surf, (0, GROUND_Y))
                    cena_surf2.blit(castle_surf, (0, 0))
                    animacao_zoom_inicio(cena_surf2)
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if g["state"] == "playing" and g["arrow_cd"] <= 0:
                    ox, oy = ARCHER_ORIGIN
                    cd_base = 0.25
                    cd_real = cd_base * g.get("bonus_cd_fator", 1.0)
                    bonus_d = g.get("bonus_dano", 0)
                    vendaval    = g.get("vendaval", False)

                    if vendaval:
                        for ang_off in (-15, 0, 15):
                            ang_rad = math.radians(ang_off)
                            dx_ = mx - ox
                            dy_ = my - oy
                            base_ang = math.atan2(dy_, dx_)
                            novo_ang = base_ang + ang_rad
                            tx_ = ox + math.cos(novo_ang) * 500
                            ty_ = oy + math.sin(novo_ang) * 500
                            a = PlayerArrow(ox, oy, tx_, ty_)
                            a._bonus_dano = bonus_d
                            g["player_arrows"].append(a)
                    else:
                        a = PlayerArrow(ox, oy, mx, my)
                        a._bonus_dano = bonus_d
                        g["player_arrows"].append(a)

                    g["arrow_cd"] = cd_real

        if g["state"] == "playing":
            bridge   = g["bridge"]
            enemies  = g["enemies"]
            particles= g["particles"]
            invaders = g["castle_invaders"]
            p_arrows = g["player_arrows"]
            dragons  = g["dragons"]
            trebuchets = g["trebuchets"]

            if g["arrow_cd"] > 0:
                g["arrow_cd"] -= dt
            bridge.update(dt)
            if bridge.shake > 0:
                g["shake"] = bridge.shake
            if not bridge.wall_alive and g["prev_wall_alive"]:
                castle_surf = build_castle_surf(g["bridge"], g["castle_hp"])
                g["prev_wall_alive"] = False
            for e in list(enemies):
                e.update(dt, enemies, bridge, particles, invaders)
            castle_hp_ref = [g["castle_hp"]]
            for d in dragons:
                d.update(dt, castle_hp_ref, particles)
            for t in trebuchets:
                t.update(dt, bridge, particles)
            g["castle_hp"] = castle_hp_ref[0]
            g["dragons"]    = [d for d in dragons    if d.alive or d.particulas_fogo]
            g["trebuchets"] = [t for t in trebuchets if t.alive]

            for a in p_arrows:
                if not a.alive:
                    continue
                a.x += a.vx * dt
                a.y += a.vy * dt
                if a.x < -20 or a.x > largura+20 or a.y < -20 or a.y > altura+20:
                    a.alive = False
                    continue
                bonus_d   = getattr(a, "_bonus_dano", 0)
                hit = False
                for e in enemies:
                    if not e.alive or e.passed:
                        continue
                    if e.x <= a.x <= e.x + e.W and e.y - e.H <= a.y <= e.y:
                        e.hit(particles, bonus_d)
                        a.alive = False
                        hit = True
                        break
                if not hit:
                    for d in g["dragons"]:
                        if d.alive and d.colide_flecha(a.x, a.y):
                            d.hit(particles, bonus_d)
                            a.alive = False
                            hit = True
                            break
                if not hit:
                    for t in g["trebuchets"]:
                        if t.alive and t.colide_flecha(a.x, a.y):
                            t.hit(particles, bonus_d)
                            a.alive = False
                            hit = True
                            break
                        if not hit:
                            for r in t.rocks:
                                if r.alive and r.colide_flecha(a.x, a.y):
                                    r.hit(particles)
                                    a.alive = False
                                    hit = True
                                    break
                        if hit:
                            break
            g["player_arrows"] = [a for a in p_arrows if a.alive]
            newly_dead = [e for e in enemies if not e.alive and not e.passed and not e.counted]
            for e in newly_dead:
                e.counted = True
            newly_dead_dragons = [d for d in dragons if not d.alive and not d.passed and not d.counted]
            for d in newly_dead_dragons:
                d.counted = True
            newly_dead_trebs   = [t for t in trebuchets if not t.alive and not t.counted]
            for t in newly_dead_trebs:
                t.counted = True
            g["kills"] += len(newly_dead) + len(newly_dead_dragons) + len(newly_dead_trebs)
            newly_passed = [e for e in enemies if e.passed]
            if newly_passed:
                g["castle_hp"] -= len(newly_passed)
                for e in newly_passed:
                    e.passed = False
                    e.alive  = False
            g["enemies"] = [e for e in enemies if e.alive and e.x < largura+60]
            for inv in invaders:
                inv.update(dt)
            g["castle_invaders"] = [inv for inv in invaders if not inv.done]
            for p in particles:
                p.update(dt)
            g["particles"] = [p for p in particles if p.life > 0]
            won = wm.update(dt, g["enemies"], particles, g["dragons"], g["trebuchets"])
            if won:
                g["state"] = "won"
                leaderboard_add(g["kills"])
            elif g["castle_hp"] <= 0:
                g["state"] = "lost"
                leaderboard_add(g["kills"])
            if g["shake"] > 0:
                g["shake"] -= 1

        shake_off = (0, 0)
        if g["shake"] > 0:
            shake_off = (random.randint(-3,3), random.randint(-3,3))

        draw_sky()
        draw_ground(shake_off)
        draw_castle(shake_off, castle_surf)
        g["bridge"].draw()
        for e in g["enemies"]:
            e.draw()
        for d in g["dragons"]:
            d.draw()
        for t in g["trebuchets"]:
            t.draw()
        for inv in g["castle_invaders"]:
            inv.draw()
        g["auto_archer"].draw()
        for a in g["player_arrows"]:
            a.draw()
        for p in g["particles"]:
            p.draw()
        draw_hud(g["bridge"], g["wave_mgr"].wave, g["kills"], TOTAL_WAVES, g["castle_hp"], g)
        if g["state"] == "playing" and g["wave_mgr"].waiting:
            w = g["wave_mgr"].wave
            t_left = max(0, 3.5 - g["wave_mgr"].between_t)
            msg = FONT_MD.render(f"Onda {w-1} concluída!   Próxima onda em {t_left:.1f}s", True, YELLOW)
            tela.blit(msg, (largura//2 - msg.get_width()//2, altura//2-20))
        if g["state"] == "won":
            draw_message("VITÓRIA!", f"Castelo defendido!  Abatidos: {g['kills']}", GREEN_UI)
        elif g["state"] == "lost":
            draw_message("DERROTA", "3 invasores entraram no castelo!", RED_UI)
        draw_crosshair(mx, my)
        pygame.display.flip()

    pygame.mouse.set_visible(True)
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()