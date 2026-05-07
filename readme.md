
# 🏰 CASTELO — Relatório README

## Descrição Geral

**Castelo** é um jogo de defesa de torre (*tower defense*) desenvolvido em Python com Pygame, no qual o jogador controla um arqueiro posicionado em um castelo e deve defender sua fortaleza contra ondas crescentes de inimigos (guerreiros, elite, dragões e trabucos).

Este README é um relatório do programa focado nos requisitos do trabalho e como eles forem atendidos, para o relatório focado no código tem o docs.md

## Link do vídeo apresentando o jogo
https://www.youtube.com/watch?v=xkQzFZUJ8mg
---

## 📋 Requisitos do Sistema

```
Python 3.8+
pygame 2.x
Arquivos de imagem:
  - 696.jpg   (textura do chão)
  - flag.png  (textura da bandeira do castelo)
```

### Instalação

```bash
pip install pygame
python castelo.py
```

---

## 🎮 Mecânicas do Jogo

| Mecânica | Descrição |
|---|---|
| **Ondas** | Infinitas, dificuldade crescente. A cada onda o tamanho aumenta e o intervalo de spawn diminui |
| **Ponte Levadiça** | `[ESPAÇO]` — cai e esmaga inimigos. Tem HP próprio e cooldown |
| **Flechas** | `[CLIQUE]` — dispara em direção ao cursor com cooldown |
| **Dragões** | Voam (ondas múltiplas de 10), passam pelo castelo e reduzem HP |
| **Trabucos** | Ficam parados e atiram pedras na ponte (ondas múltiplas de 5) |
| **Cards** | A cada onda, escolha um de 3 upgrades aleatórios |
| **HP do Castelo** | 3 corações — inimigos que chegam na porta removem 1 |
| **Leaderboard** | Top 5 partidas salvas em memória |

---

## 📊 Resumo de Implementação

| Critério | Implementação | Funções/Classes | Onde foi implementado no jogo |
|---|---|---|---|
| **Set Pixel** | ✅ Base de toda rasterização | `setPixel`, `get_pixel` | Todos os desenhos do jogo utilizam esta primitiva |
| **Linha** | ✅ DDA + Bresenham | `dda`, `dda_largura`, `bresenham` | Céu, chão, contornos do castelo, dragão, trabuco, HUD e polígonos |
| **Círculo** | ✅ Midpoint Circle | `midpoint_circle`, `midpoint_circle_filled` | Lua da abertura, rodas do trabuco, olhos, cursor, partículas |
| **Elipse** | ✅ Midpoint Ellipse | `midpoint_ellipse`, `midpoint_ellipse_filled` | Corpo/cabeça do dragão, inimigos, ornamentos da abertura |
| **Flood Fill** | ✅ Iterativo com pilha | `flood_fill_iterativo` | Interior da lua, escudos da abertura e círculos decorativos |
| **Scanline** | ✅ Simples + gradiente + textura | `scanline_fill`, `scanline_gradient`, `scanline_texture` | Castelo, inimigos, dragão, HUD, chão texturizado e bandeira |
| **Translação** | ✅ Matriz homogênea 3×3 | `translacao`, `aplica_transformacao` | Posicionamento de objetos, escudos e transformação janela→viewport |
| **Escala** | ✅ Transformação geométrica | `escala`, `animacao_zoom_inicio` | Zoom inicial, escudos crescendo, cards animados e mini-castelo |
| **Rotação** | ✅ Transformação geométrica | `rotacao`, `Trebuchet.draw` | Braço do trabuco, rodas, escudos, losangos e flechas decorativas |
| **Animação 2D** | ✅ Temporal e procedural | `animacao_abertura`, `animacao_zoom_inicio` | Tela inicial, zoom, inimigos, dragão, ponte, partículas e cards |
| **Janela/Viewport** | ✅ Transformação de coordenadas | `janela_viewport`, `rasteriza_janela_viewport` | Zoom inicial e renderização da cena no viewport |
| **Cohen-Sutherland** | ✅ Recorte de segmentos | `cohen_sutherland`, `codigo_regiao` | Escudos, estrelas, cruzes e clipping do zoom |
| **Textura** | ✅ UV interpolado por scanline | `scanline_texture` | Chão do jogo, bandeira e cena da animação de zoom |
| **Input Mouse** | ✅ Interação em tempo real | Eventos `pygame.MOUSEBUTTONDOWN` | Disparo de flechas, navegação do menu e seleção de cards |
| **Input Teclado** | ✅ Controle do jogo | Eventos `pygame.KEYDOWN` | Ponte levadiça, restart, seleção de upgrades e saída |
| **Menu Interativo** | ✅ Interface animada | `menu_principal`, `tela_de_cards` | Menu principal, leaderboard e sistema de upgrades |

---

## ✅ Critérios Atendidos — Evidências no Código

### a) Set Pixel

**Função:** `setPixel(superficie, x, y, cor)` e `get_pixel(surface, x, y)`

```python
def setPixel(superficie, x, y, cor):
    if 0 <= x < superficie.get_width() and 0 <= y < superficie.get_height():
        superficie.set_at((x, y), cor)
```

Toda rasterização do projeto é construída sobre esta primitiva fundamental. Nenhum desenho é feito diretamente pelas APIs do Pygame — tudo passa por `setPixel`.

---

### b) Primitivas de Rasterização

#### 🔷 Linha — Algoritmo DDA

```python
def dda(superficie, x0, y0, x1, y1, cor):
    dx = x1 - x0
    dy = y1 - y0
    passos = max(abs(dx), abs(dy))
    x_inc = dx / passos
    y_inc = dy / passos
    for _ in range(passos + 1):
        setPixel(superficie, round(x), round(y), cor)
        x += x_inc
        y += y_inc
```

**Uso no projeto:**
- Preenchimento do gradiente do céu (`sky_surf`) — cada linha horizontal do céu é desenhada com `dda`
- Preenchimento do chão (`ground_surf`)
- Linhas com espessura via `dda_largura` (corpo do dragão, hastes, flechas do arqueiro etc.)

#### 🔷 Linha — Algoritmo de Bresenham

```python
def bresenham(superficie, x0, y0, x1, y1, cor):
    steep = abs(y1 - y0) > abs(x1 - x0)
    # troca de eixos se necessário (steep)
    d = 2 * dy - dx
    for x in range(x0, x1 + 1):
        setPixel(superficie, ...)
        if d > 0:
            y += ystep; d += incNE
        else:
            d += incE
```

**Uso no projeto:**
- Contornos de todos os polígonos (`desenhar_poligono`)
- Bordas do castelo, portão, torre, janelas
- Contorno dos cards de upgrade
- Recorte Cohen-Sutherland → resultado desenhado com `bresenham`
- Braço do trabuco, rodas, estruturas
- Corpo e membros do dragão

#### 🔷 Circunferência — Midpoint Circle (Bresenham Circular)

```python
def midpoint_circle(superficie, cx, cy, raio, cor):
    d = 1 - raio
    while x < y:
        x += 1
        if d < 0: d += 2*x + 1
        else:
            y -= 1
            d += 2*(x - y) + 1
        plot8(x, y)   # simetria de 8 octantes
```

**Uso no projeto:**
- **Tela de abertura:** lua pulsante (`midpoint_circle`) com halo externo
- Círculos decorativos nos cantos da abertura
- Rodas do trabuco
- Olhos dos inimigos
- Cursor crosshair (`draw_crosshair`)
- HP bar do dragão (borda)
- Partículas de explosão (`midpoint_circle_filled`)

#### 🔷 Elipse — Midpoint Ellipse

```python
def midpoint_ellipse(superficie, cx, cy, rx, ry, cor):
    # Região 1: dx < dy
    while dx < dy:
        plot4(x, y)
        ...
    # Região 2: y >= 0
    while y >= 0:
        plot4(x, y)
        ...
```

**Uso no projeto:**
- **Tela de abertura:** duas elipses decorativas animadas (`_desenhar_ornamentos_abertura`)
- Cabeça dos inimigos (`midpoint_ellipse`)
- Corpo do dragão (`midpoint_ellipse_filled`)
- Barriga do dragão

---

### c) Preenchimento de Regiões

#### 🎨 Flood Fill Iterativo

```python
def flood_fill_iterativo(superficie, x, y, cor_preenchimento, cor_borda):
    pilha = [(x, y)]
    while pilha:
        x, y = pilha.pop()
        cor_atual = superficie.get_at((x, y))[:3]
        if cor_atual == cor_borda or cor_atual == cor_preenchimento:
            continue
        setPixel(superficie, x, y, cor_preenchimento)
        pilha.append((x+1,y)); pilha.append((x-1,y))
        pilha.append((x,y+1)); pilha.append((x,y-1))
```

**Uso no projeto:**
- **Tela de abertura:** preenchimento do interior da lua após rasterização do círculo
- Preenchimento dos círculos decorativos dos cantos
- Preenchimento dos escudos animados na abertura (`_desenhar_escudo`)

#### 🎨 Scanline Fill

```python
def scanline_fill(superficie, pontos, cor_preenchimento):
    for y in range(y_min, y_max):
        # calcula interseções com cada aresta do polígono
        intersecoes_x.sort()
        for i in range(0, len(intersecoes_x), 2):
            for x in range(x_inicio, x_fim + 1):
                setPixel(superficie, x, y, cor_preenchimento)
```

**Uso no projeto:**
- Preenchimento de **todos** os polígonos sólidos do jogo: corpo dos inimigos, guerreiros, elite, trabuco, estruturas do castelo, cards de upgrade, botões do menu, painéis HUD, ícones dos cards
- Corpo do dragão (cauda, asas, corpo, cabeça, fogo)
- Chão texturizado (base da camada de grama)
- Losangos do leaderboard, flechas decorativas do menu

#### 🎨 Scanline com Gradiente por Vértice

```python
def scanline_gradient(superficie, pontos, cores):
    for y in range(y_min, y_max + 1):
        # interpola cor ao longo de cada aresta
        for x in range(x_ini, x_fim + 1):
            t2 = (x - x_ini) / span
            r = int(ra + t2 * (rb - ra))
            g = int(ga + t2 * (gb - ga))
            b = int(ba + t2 * (bb - ba))
            setPixel(superficie, x, y, (r, g, b))
```

**Uso no projeto:**
- **Parede do castelo** — gradiente da cor `CASTLE_MID` (topo) até versão mais escura (base)
- **Ponte levadiça** — gradiente de `BRIDGE_COL` (lado pivot) até cor escura (ponta)

---

### d) Transformações Geométricas

Implementadas como matrizes 3×3 homogêneas:

```python
def translacao(tx, ty):
    return [[1,0,tx],[0,1,ty],[0,0,1]]

def escala(sx, sy):
    return [[sx,0,0],[0,sy,0],[0,0,1]]

def rotacao(theta):
    c, s = math.cos(theta), math.sin(theta)
    return [[c,-s,0],[s,c,0],[0,0,1]]

def multiplica_matrizes(a, b): ...   # produto de matrizes 3x3

def aplica_transformacao(m, pontos): ...  # aplica M a lista de (x,y)
```

#### Translação
- Escudos posicionados em diferentes locais da tela de abertura
- Transformação janela→viewport (`janela_viewport`) aplica translação para reposicionar a cena
- Posicionamento dos mini-elementos do menu (`_pontos_mini_castelo`)

#### Escala
- **Animação de zoom** (`animacao_zoom_inicio`): `zoom_fator` vai de 2.5 → 1.0, aplicado via matriz de escala na transformação janela/viewport
- Escudos da abertura crescem de escala 0 → 1 durante a animação
- Ícones dos cards do menu utilizam escala para animar a confirmação (`_animacao_confirmacao_card`)
- Mini-castelo do menu animado com `pulso = 1.0 + 0.04 * sin(t)`

#### Rotação
- **Braço do trabuco**: `rotacao(ang_rad)` composto com `translacao(pivo_x, pivo_y)` — a ponta e a contraponta são calculadas aplicando a transformação a pontos locais
- **Rodas do trabuco**: raios giram com `rotacao(anim_t * 2 + i * pi/2)`
- **Escudos da tela de abertura**: `theta_val = (1 - s_val) * 2*pi` — giram enquanto aparecem
- **Losangos do menu/leaderboard**: rotação contínua `tempo * 1.4`
- **Flechas decorativas do menu**: `ang_f = math.pi * (0 if sinal > 0 else 1)`

---

### e) Animação 2D

#### Tela de Abertura (`animacao_abertura`)

```python
prog = min(1.0, tempo / DURACAO)
clip_hw = int(largura / 2 * prog)
# janela se expande do centro para as bordas
# escudos aparecem em sequência com escala+rotação
# lua pulsa: raio = 28 + 4*sin(tempo*1.4)
# elipses oscilam em tamanho
# fade-out final com overlay alpha
```

Elementos animados:
- **Janela de recorte** que se expande progressivamente
- **5 escudos** que aparecem com rotação e escala
- **Lua** pulsante (raio oscilante)
- **Elipses** com tamanho oscilante
- **Título** com fade-in
- **Fade-out** para preto ao final

#### Animação de Zoom de Início (`animacao_zoom_inicio`)

```python
prog_suave = 1.0 - (1.0 - prog) ** 3   # ease-out cúbico
zoom_fator = 2.5 - 1.5 * prog_suave    # 2.5 → 1.0
```

A cena inicial é renderizada com zoom que vai diminuindo suavemente (ease-out cúbico), usando a transformação janela/viewport com `scanline_texture`.

#### Animações In-Game

| Elemento | Animação |
|---|---|
| Inimigos | Pernas oscilam com `sin(anim_t)` |
| Dragão | Bob vertical (`BOB_AMP * sin(anim_t)`), batimento de asas (`wing_y = bat * 28`) |
| Trabuco | Braço gira ao lançar (`braco_ang += 280 * dt`), rodas giram continuamente |
| Ponte | Cai e sobe com velocidade angular |
| Partículas | Gravidade, velocidade, fade por vida |
| Cards | Pulso de cor (`0.55 + 0.45 * sin(anim_t * 5.5)`), partículas brilhantes |
| Estrelas do menu | Piscam com `sin(tempo * 1.1 + fase)` |
| Mini-castelo do menu | Pulso de escala |
| Screen shake | Offset aleatório quando castelo/ponte tomam dano |

---

### f) Janela e Viewport

#### Implementação

```python
def janela_viewport(janela, viewport):
    Wxmin, Wymin, Wxmax, Wymax = janela
    Vxmin, Vymin, Vxmax, Vymax = viewport
    sx = (Vxmax - Vxmin) / (Wxmax - Wxmin)
    sy = (Vymin - Vymax) / (Wymax - Wymin)   # eixo Y invertido
    m = identidade()
    m = multiplica_matrizes(translacao(-Wxmin, -Wymin), m)
    m = multiplica_matrizes(escala(sx, sy), m)
    m = multiplica_matrizes(translacao(Vxmin, Vymax), m)
    return m
```

A transformação encadeia **translação + escala + translação** — demonstrando ambas as transformações dentro da janela/viewport.

#### Uso — Animação de Zoom (`animacao_zoom_inicio`)

```python
hw = (largura / 2.0) * zoom_fator
janela   = (cx_mundo - hw, cy_mundo - hh, cx_mundo + hw, cy_mundo + hh)
viewport = (0, 0, largura, altura)
m = janela_viewport(janela, viewport)
pts_viewport = aplica_transformacao(m, cena_poligono)
scanline_texture(tela, pts_viewport_int, uvs, cena_surf)
```

- **Janela de mundo**: região que varia de grande (zoom out) a tamanho real (zoom in)
- **Viewport**: tela inteira (1000×560)
- O polígono da cena é transformado para coordenadas de dispositivo e rasterizado com textura

#### Uso — Rasterização Direta (`rasteriza_janela_viewport`)

```python
def rasteriza_janela_viewport(src, janela, viewport, dst):
    rx = janela_w / vp_w
    ry = janela_h / vp_h
    for vy in range(vp_h):
        wy = Wymin + vy * ry
        for vx in range(vp_w):
            cor = src.get_at((mapa_x[vx], wy_int))
            setPixel(dst, int(Vxmin)+vx, int(Vymin)+vy, cor)
```

Copia pixels do espaço de mundo (janela) para o espaço de dispositivo (viewport) com mapeamento direto de coordenadas.

---

### g) Recorte de Cohen-Sutherland

```python
INSIDE=0; LEFT=1; RIGHT=2; BOTTOM=4; TOP=8

def codigo_regiao(x, y, xmin, ymin, xmax, ymax):
    code = INSIDE
    if x < xmin: code |= LEFT
    elif x > xmax: code |= RIGHT
    if y < ymin: code |= TOP
    elif y > ymax: code |= BOTTOM
    return code

def cohen_sutherland(x0,y0,x1,y1,xmin,ymin,xmax,ymax):
    while True:
        if not (c0 | c1): return True, x0,y0,x1,y1   # aceita
        if c0 & c1:        return False, ...            # rejeita
        # clippa contra a borda relevante
```

**Uso no projeto:**

1. **Tela de abertura** — bordas dos escudos são recortadas pela janela em expansão:
```python
visivel, rx0,ry0,rx1,ry1 = cohen_sutherland(
    x0,y0,x1,y1,
    clip_xmin,clip_ymin,clip_xmax,clip_ymax)
if visivel:
    bresenham(sup, int(rx0),int(ry0),int(rx1),int(ry1), WHITE)
```

2. **Estrelas da abertura** — cada segmento da estrela é recortado individualmente
3. **Cruz interna dos escudos** — recorte aplicado às duas linhas da cruz
4. **Animação de zoom** — arestas do polígono da cena são recortadas pela viewport antes do desenho

---

### h) Mapeamento de Textura

```python
def scanline_texture(superficie, pontos, uvs, textura):
    for y in range(y_min, y_max):
        # interpola coordenadas UV ao longo das arestas
        for x in range(int(x_start), int(x_end)+1):
            t = (x - x_start) / (x_end - x_start)
            u = u_start + t*(u_end - u_start)
            v = v_start + t*(v_end - v_start)
            tx = int(u * (tex_w - 1))
            ty = int(v * (tex_h - 1))
            cor = textura.get_at((tx, ty))
            setPixel(superficie, x, y, cor)
```

**Uso no projeto:**

| Aplicação | Textura | UV Mapping |
|---|---|---|
| Chão do jogo | `696.jpg` | `(0,0),(1,0),(1,1),(0,1)` — cobre toda a faixa do chão |
| Animação de zoom | cena renderizada como textura | interpolado pela transformação janela/viewport |
| Bandeira do castelo | `flag.png` colorizada dinamicamente | triângulo `(0,0),(1,0.5),(0,1)` |

#### Textura da Bandeira com Colorização Dinâmica

```python
tex_colorizada = textura1.copy()
r_mul, g_mul, b_mul = flag_col[:3]
for y in range(tex_colorizada.get_height()):
    for x in range(tex_colorizada.get_width()):
        r, g, b, a = tex_colorizada.get_at((x, y))
        r = (r * r_mul) // 255
        g = (g * g_mul) // 255
        b = (b * b_mul) // 255
        tex_colorizada.set_at((x, y), (r, g, b, a))
```

A cor da bandeira muda conforme o HP do castelo: vermelho (>1 HP) → laranja (1 HP) → cinza (destruído).

---

### i) Input (Teclado e Mouse)

#### Mouse

| Ação | Efeito |
|---|---|
| Clique esquerdo (jogo) | Dispara flecha em direção ao cursor |
| Clique em card | Seleciona upgrade |
| Movimento | Crosshair personalizado segue o cursor |
| Clique em botão do menu | Navega/inicia jogo |

#### Teclado

| Tecla | Ação |
|---|---|
| `ESPAÇO` | Aciona a ponte levadiça |
| `R` | Reinicia o jogo (após vitória/derrota) |
| `1` / `2` / `3` | Seleciona card de upgrade |
| `ESC` | Sai do jogo / volta ao menu |

```python
if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
    if g["state"] == "playing" and g["arrow_cd"] <= 0:
        a = PlayerArrow(ox, oy, mx, my)
        g["player_arrows"].append(a)

if event.key == pygame.K_SPACE:
    g["bridge"].activate(g["enemies"], g["particles"])
```

**Cursor personalizado:**
```python
pygame.mouse.set_visible(False)
def draw_crosshair(mx, my):
    midpoint_circle(tela, mx, my, 10, CURSOR_COL)
    dda_largura(tela, mx-14, my, mx-6, my, CURSOR_COL, largura=2)
    # + 3 outros segmentos
```
