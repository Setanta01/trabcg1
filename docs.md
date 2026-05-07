# documentação — castelo.py

---

## visão geral

é um jogo de defesa de castelo em pygame. você controla um arqueiro que fica em cima do castelo e precisa impedir que inimigos entrem pelo portão. tem sistema de ondas, cards de vantagem entre rodadas, e alguns inimigos especiais tipo dragão e trebuchet.

a janela é 1000x560, roda a 60fps, e usa duas imagens externas: `696.jpg` pra textura do chão e `flag.png` pra bandeira do castelo.

---

## estrutura geral do código

o código é um arquivo só. ele não tem classes separadas em módulos, tudo fica junto. a ordem mais ou menos é:

1. funções de rasterização (dda, bresenham, flood fill, etc)
2. funções de transformação (escala, rotação, translação, viewport)
3. clipping (cohen-sutherland)
4. constantes visuais e de gameplay
5. animações de abertura e zoom
6. sistema de cards
7. classes de entidades (partícula, flecha, inimigo, dragão, trebuchet, ponte, arqueiro)
8. funções de desenho de cenário (chão, castelo, hud)
9. menu principal e leaderboard
10. loop principal (`main()`)

---

## funções de baixo nível (renderização manual)

todas essas funções desenham pixel a pixel, sem usar nada do pygame.draw. o objetivo era implementar os algoritmos do zero.

### `setPixel(superficie, x, y, cor)`
coloca um pixel na posição (x, y) de uma surface. faz checagem de bounds antes.

### `get_pixel(surface, x, y)`
retorna a cor de um pixel. retorna preto se estiver fora dos limites.

### `dda(superficie, x0, y0, x1, y1, cor)`
desenha uma linha pelo algoritmo DDA. divide o deslocamento pela quantidade de passos e incrementa por passo.

### `dda_largura(superficie, x0, y0, x1, y1, cor, largura=1)`
versão do DDA com espessura. usa o vetor perpendicular à linha pra deslocar e desenha várias linhas paralelas.

### `bresenham(superficie, x0, y0, x1, y1, cor)`
linha pelo algoritmo de bresenham. lida com o caso steep (linha mais vertical que horizontal) trocando x e y.

### `midpoint_circle(superficie, cx, cy, raio, cor)`
circunferência pelo algoritmo do ponto médio. usa simetria de 8 pontos.

### `midpoint_circle_filled(superficie, cx, cy, raio, cor)`
versão preenchida. em vez de plotar 8 pontos, desenha linhas horizontais entre eles.

### `midpoint_ellipse(superficie, cx, cy, rx, ry, cor)`
elipse pelo ponto médio. divide em duas regiões (dx < dy e dy <= dx) e usa incremento diferencial.

### `midpoint_ellipse_filled(superficie, cx, cy, rx, ry, cor)`
versão preenchida da elipse. coleta os extremos por linha e depois preenche tudo de uma vez.

### `flood_fill_iterativo(superficie, x, y, cor_preenchimento, cor_borda)`
flood fill iterativo com pilha. evita recursão pra não explodir a stack. para quando encontra a borda ou uma cor já preenchida.

### `draw_arc(superficie, cx, cy, rx, ry, ang_ini, ang_fim, cor, passos=60)`
arco de elipse. calcula pontos pelo ângulo e conecta com bresenham.

---

## transformações 2d

são matrizes 3x3 (coordenadas homogêneas) pra fazer transformações afins.

### `identidade()`
retorna a matriz identidade 3x3.

### `translacao(tx, ty)`
matriz de translação.

### `escala(sx, sy)`
matriz de escala.

### `rotacao(theta)`
matriz de rotação em radianos. usa cos/sin padrão.

### `multiplica_matrizes(a, b)`
multiplicação de duas matrizes 3x3. força bruta com três loops.

### `aplica_transformacao(m, pontos)`
aplica uma matriz a uma lista de pontos (x, y). retorna lista de pontos transformados.

### `janela_viewport(janela, viewport)`
cria a matriz de mapeamento janela → viewport. composição de translação, escala e outra translação.

---

## clipping

### `cohen_sutherland(x0, y0, x1, y1, xmin, ymin, xmax, ymax)`
clipping de segmento de reta. retorna `(visivel, x0, y0, x1, y1)`. se o segmento tá fora, retorna `(False, None, None, None, None)`.

os códigos de região são: `LEFT=1`, `RIGHT=2`, `BOTTOM=4`, `TOP=8`, `INSIDE=0`.

---

## preenchimento de polígonos

### `scanline_fill(superficie, pontos, cor_preenchimento)`
preenche um polígono arbitrário linha por linha. pra cada y, calcula as interseções com as arestas e preenche entre pares.

### `scanline_gradient(superficie, pontos, cores)`
igual ao scanline_fill, mas interpola cor ao longo das arestas e do span horizontal. cada vértice tem uma cor associada.

### `scanline_texture(superficie, pontos, uvs, textura)`
mapeamento de textura por scanline. interpola coordenadas UV e pega o pixel correspondente na textura.

### `desenhar_poligono(superficie, pontos, cor)`
só o contorno. liga os vértices em sequência com bresenham, fechando no final.

### `desenhar_poligono_largura(superficie, pontos, cor, largura=1)`
contorno com espessura. desvia as linhas perpendicularmente baseado no maior eixo.

---

## polígonos utilitários

### `fill_rect(superficie, x, y, largura, altura, cor)`
wrapper de scanline_fill pra retângulo.

### `draw_rect_outline(superficie, x, y, largura, altura, cor)`
contorno de retângulo via desenhar_poligono.

---

## surfaces e zoom

### `scale_surface_manual(src, new_w, new_h)`
escala uma surface por nearest neighbor. pré-computa o mapa de x pra não recalcular dentro do loop interno.

### `zoom_surface_janela_viewport(src, zoom_fator, viewport)`
aplica zoom centrado usando a transformação de janela-viewport. zoom_fator > 1 = afastado, < 1 = aproximado.

### `rasteriza_janela_viewport(src, janela, viewport, dst)`
rasteriza uma surface `src` dentro de uma janela de mundo num viewport de destino, escrevendo no `dst`.

### `copy_surface_manual(src, dst, offset_x, offset_y)`
copia pixels de src pra dst com offset. feito manualmente (sem blit).

---

## animações de tela

### `animacao_abertura()`
tela de abertura com escudos que aparecem girando, ornamentos (lua, elipses, estrelas, círculos nos cantos) e clipping retangular que expande do centro. dura 2.5s + 0.8s de fade. pode ser pulada com qualquer tecla.

### `animacao_zoom_inicio(cena_surf)`
transição de entrada no jogo. faz zoom out de 2.5x pra 1x usando scanline_texture com a transformação de viewport. dura 1.8s.

---

## sistema de cards

entre ondas, o jogador escolhe uma de três vantagens sorteadas.

### catálogo (`CATALOGO_CARDS`)
lista de dicts com os campos: `id`, `titulo`, `desc`, `icone`, `cor`, `cor_escura`.

cards disponíveis:
- `mais_dano` — +1 de dano por flecha
- `tiro_rapido` — cooldown de flecha multiplicado por 0.6
- `vendaval` — dispara 3 flechas em leque (15°, 0°, -15°)
- `muralha_hp` — portão recupera 30 hp (e ressuscita se tiver destruído)
- `castelo_hp` — castelo recupera 1 ponto de vida
- `ponte_forte` — +50 no hp máximo do portão
- `recarga_ponte` — cooldown do portão multiplicado por 0.7

### `sortear_cards(n, excluir_ids)`
sorteia n cards aleatórios do catálogo, excluindo ids específicos. usado pra não oferecer vendaval de novo se já tiver.

### `_aplicar_card(card, g)`
aplica o efeito do card no estado do jogo `g`.

### `tela_de_cards(cards_sorteados, g, fundo_snap)`
interface de seleção de card. mostra os 3 cards, permite clicar ou pressionar 1/2/3. hover tem animação de pulso na cor e partículas. depois de escolher, chama `_animacao_confirmacao_card`.

### `_animacao_confirmacao_card(card, fundo_snap)`
animação de confirmação: texto com o nome do card cresce e desaparece em ~1s.

---

## funções de ícone dos cards

funções que desenham os ícones usando as primitivas de baixo nível:

- `_desenhar_icone_flecha` — formato de seta com scanline
- `_desenhar_icone_escudo` — hexágono com cruz
- `_desenhar_icone_coracao` — dois círculos + triângulo
- `_desenhar_icone_relogio` — círculo cheio + ponteiros
- `_desenhar_icone_vendaval` — três linhas divergentes com bolinhas na ponta

---

## classes de entidades

### `Particle`
partícula de efeito. tem posição, velocidade, raio e vida. gravidade de 12 unidades. diminui de tamanho com o tempo. desenhada com midpoint_circle_filled.

**campos:** `x`, `y`, `vx`, `vy`, `col`, `life`, `r`

**métodos:**
- `update(dt)` — move, aplica gravidade, diminui vida e raio
- `draw()` — desenha se ainda viva

---

### `PlayerArrow`
flecha disparada pelo jogador.

**velocidade:** 620 px/s

**construtor:** recebe origem e alvo, calcula direção normalizada.

**campos:** `x`, `y`, `vx`, `vy`, `ang`, `alive`

**métodos:**
- `update(dt, enemies, particles)` — move, verifica saída de tela e colisão com inimigos
- `draw()` — linha com dda_largura + bolinha na ponta

a detecção de colisão é por bounding box do inimigo.

---

### `CastleInvader`
inimigo que já passou pelo portão. anda pra dentro do castelo e some gradualmente (alpha diminui).

**campos:** `x`, `y`, `speed`, `alpha`, `elite`, `done`

**métodos:**
- `update(dt)` — move e diminui alpha
- `draw()` — retângulo simples com contorno

---

### `Enemy`
inimigo terrestre. usa o catálogo `CATALOGO_MONSTROS` pra definir atributos.

**construtor:** recebe wave e tipo. posição inicial fora da tela à esquerda.

**campos relevantes:** `tipo`, `W`, `H`, `hp`, `max_hp`, `dano`, `intervalo`, `speed`, `alive`, `passed`, `flash`, `attack_timer`, `anim_t`

**métodos:**
- `update(dt, enemies, bridge, particles, castle_invaders)` — move o inimigo, verifica bloqueio por outros inimigos e pela ponte, ataca a ponte se bloqueado. se passar pelo portão, vira CastleInvader.
- `hit(particles, bonus_dano=0)` — recebe dano, pisca, e se morrer gera partículas
- `hit_explosivo(particles, enemies, bonus_dano, raio)` — dano em área nos inimigos próximos
- `draw()` — corpo com pernas animadas por seno, cabeça elíptica, olhos, barra de hp

**tipos disponíveis (`CATALOGO_MONSTROS`):**
- `guerreiro` — hp 1, velocidade 1.0, dano 8/0.8s. aparece da onda 1.
- `elite` — hp 3, velocidade 1.2, dano 18/0.5s. aparece da onda 4, chance 25%.

---

### `Dragon`
inimigo voador. aparece em múltiplos nas ondas múltiplas de 10.

**velocidade:** 1.8 px/frame (multiplicado por 60*dt)

**hp:** 20

**voo:** y = 180 + oscilação senoidal (amplitude 18, frequência 2.2)

**campos relevantes:** `x`, `y`, `alive`, `passed`, `hp`, `flash`, `anim_t`, `fogo_t`, `particulas_fogo`

**métodos:**
- `update(dt, castle_hp_ref, particles)` — move, oscila, emite partículas de fogo, reduz hp do castelo se passar pela tela
- `hit(particles, bonus_dano)` — recebe dano, e se morrer gera 22 partículas
- `colide_flecha(ax, ay)` — bounding box simples
- `draw()` — sprite completo: cauda, asas com batida animada, corpo, cabeça com olho, fogo saindo da boca, barra de hp

---

### `TrebuchetRock`
projétil lançado pelo trebuchet. segue trajetória balística.

**construtor:** calcula velocidade inicial (vx, vy) com física de projétil pra chegar no alvo em tempo `t = |dx|/420`.

**gravidade:** 500 px/s²

**métodos:**
- `update(dt, bridge, particles)` — move com física, verifica colisão com chão (gera poeira) e com castelo (dano 15 no portão)
- `colide_flecha(ax, ay)` — círculo com raio+4
- `hit(particles)` — destrói e gera partículas
- `draw()` — círculo cinza com destaque escuro

---

### `Trebuchet`
inimigo de artilharia. avança até uma posição fixa e começa a atirar pedras de 3.5 em 3.5 segundos. aparece nas ondas múltiplas de 5.

**hp:** 5

**campos relevantes:** `x`, `y`, `alive`, `parado`, `stop_x`, `fire_t`, `braco_ang`, `lancando`, `rocks`

**métodos:**
- `update(dt, bridge, particles)` — avança até stop_x, depois conta o timer de disparo e lança rocks. anima o braço durante o lançamento.
- `hit(particles, bonus_dano)` — recebe dano
- `colide_flecha(ax, ay)` — bounding box incluindo o braço (altura extra de 30px)
- `draw()` — rodas animadas com matriz de rotação, base, torre, braço com ângulo, contrapeso, funda, rocks, barra de hp

---

### `Bridge`
o portão levadio. pode ser abaixado manualmente pra esmagar inimigos.

**hp máximo:** 100

**estados:** `"up"` (levantado), `"falling"` (caindo a 140°/s), `"rising"` (subindo a 80°/s)

**cooldown padrão:** 3.5s

**campos relevantes:** `angle`, `phase`, `cooldown`, `hp`, `wall_alive`, `shake`

**métodos:**
- `activate(enemies, particles)` — inicia queda, mata inimigos que estiverem na área de esmagamento
- `update(dt)` — avança o ângulo conforme a fase, gerencia cooldown, define wall_alive baseado no hp
- `is_blocking()` — retorna True se angle > 5°
- `tip_x()` — posição x da ponta da ponte: `PIVOT_X - BRIDGE_LEN * cos(angle)`
- `draw()` — gradiente de cor, linhas de travessas, contorno duplo
- `draw_hp_bar(x, y, w, h)` — barra de hp com cor variando por porcentagem

---

### `AutoArcher`
o arqueiro do castelo. só é visual, não tem lógica de disparo automático. representa de onde as flechas do jogador saem.

**posição fixa:** (CASTLE_X + 30, CASTLE_Y - 10)

**draw():** retângulo pra corpo, círculo pra cabeça, arco do arco, corda do arco

---

## funções de cenário

### `draw_sky()`
blit do gradiente de céu pré-computado em `sky_surf`. o gradiente vai de `SKY_TOP = (20,24,60)` a `SKY_BOT = (60,40,90)`.

### `draw_ground(shake_off)`
blit de `ground_tex_surf` com offset de shake. a surface tem textura de pedra no chão e faixa de grama em cima.

### `build_castle_surf(bridge, castle_hp)`
constrói uma surface SRCALPHA com o castelo inteiro:
- parede com gradiente
- detalhes de tijolos com draw_rect_outline
- ameixa superior com fill_rect
- torre com janela
- portão com arco
- bandeira com textura colorida (cor varia com castle_hp)
- se o portão tiver destruído, adiciona rachaduras (linhas diagonais)

retorna a surface pra ser reutilizada sem reconstruir todo frame.

### `draw_castle(shake_off, castle_surf)`
blit da castle_surf com offset de shake.

---

## hud

### `draw_hud(bridge, wave, kills, total_waves, castle_hp, g)`
faixa no topo e mensagens no rodapé:
- barra de hp do portão (ou "portão destruído")
- número da onda centralizado
- contador de abatidos
- corações do castelo (3 losangos vermelhos)
- status do portão (cooldown, em movimento, ou pronto)
- ícones de bônus ativos no canto inferior

### `draw_crosshair(mx, my)`
mira customizada: círculo + 4 traços perpendiculares.

### `draw_message(text, sub, color)`
tela de fim de jogo com overlay escuro, texto grande e instrução pra reiniciar.

---

## ondas (`WaveManager`)

### campos
- `wave` — número da onda atual
- `spawned` — quantos inimigos já foram spawnados nessa onda
- `spawn_t` — timer de spawn
- `between_t` — timer entre ondas (3.5s)
- `waiting` — se tá no intervalo entre ondas
- `card_pendente` — flag que avisa o loop principal que precisa mostrar a tela de cards

### propriedades
- `size` — tamanho da onda: `wave * 2 + 4`
- `interval` — intervalo entre spawns: `2.2 * 0.9^(wave-1)` (vai ficando mais rápido)

### `update(dt, enemies, particles, dragons, trebuchets)`
- conta o timer e spawna inimigos
- a cada múltiplo de 10, spawna `wave//10` dragões
- a cada múltiplo de 5, spawna `wave//5` trebuchets
- quando a onda acaba (spawnou tudo e não tem mais nada vivo), avança pra próxima e ativa `card_pendente`
- retorna `True` se chegou na onda final (vitória)

### `_sortear_tipo_monstro(wave)`
sorteia um tipo de monstro baseado na onda atual e nas chances do catálogo. sempre tem fallback pra `"guerreiro"`.

---

## menu e leaderboard

### `menu_principal(leaderboard)`
tela de menu com animação: estrelas piscando, mini castelo pulsando, losangos girando, decorações voando. tem três botões: iniciar, recordes, sair.

a tela de recordes mostra os 5 maiores, com losangos girando pra top 3.

retorna `"start"` quando o jogador clica em iniciar.

### `leaderboard_add(kills)`
adiciona um resultado, ordena decrescente e mantém só os 5 maiores.

---

## loop principal (`main()`)

`new_game()` cria o estado inicial do jogo como um dicionário com todos os campos:

```python
{
    "bridge", "enemies", "particles", "castle_invaders",
    "player_arrows", "dragons", "trebuchets", "auto_archer",
    "wave_mgr", "kills", "castle_hp", "state",
    "shake", "arrow_cd", "prev_wall_alive",
    "bonus_dano", "bonus_cd_fator", "vendaval"
}
```

**fluxo:**
1. animação de abertura
2. menu principal
3. animação de zoom de entrada
4. loop de gameplay

**no loop:**
- checa se tem card pendente e abre a tela de cards
- processa eventos: disparo de flecha (com vendaval se ativo), ativação do portão, reinício
- atualiza bridge, inimigos, dragões, trebuchets, flechas, partículas, invaders
- contagem de kills: marca `counted = True` pra não contar duas vezes
- aplica dano ao castelo por invasores
- chama as funções de desenho em ordem: céu, chão, castelo, ponte, inimigos, arqueiro, flechas, partículas, hud
- verifica condição de vitória/derrota

**condição de derrota:** castle_hp <= 0

**condição de vitória:** wave_mgr retorna True (onda final completa)

---

## constantes importantes

| nome | valor | uso |
|---|---|---|
| `largura, altura` | 1000, 560 | dimensão da janela |
| `GROUND_Y` | altura - 80 = 480 | y do chão |
| `CASTLE_X` | 760 | x onde o castelo começa |
| `CASTLE_Y` | GROUND_Y - 220 = 260 | y do topo do castelo |
| `PIVOT_X, PIVOT_Y` | 760, 480 | ponto de rotação da ponte |
| `BRIDGE_LEN` | 160 | comprimento da ponte |
| `GATE_X, GATE_W, GATE_H` | 770, 60, 80 | posição e tamanho do portão |
| `TOTAL_WAVES` | 10000 | número de ondas pra vitória |
| `ARCHER_ORIGIN` | (CASTLE_X+30, CASTLE_Y-10) | origem das flechas do jogador |

---

## dependências externas

- `pygame` — janela, input, surface, blit, fonte
- `random` — spawn de inimigos, partículas, posições variadas
- `math` — trigonometria pra transformações, trajetórias, animações
- `sys` — sys.exit() e sys.setrecursionlimit (10000, pro flood fill)
- `696.jpg` — textura do chão
- `flag.png` — textura da bandeira (recolorizada em runtime)
