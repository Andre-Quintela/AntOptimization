from PIL import Image, ImageDraw, ImageFont
import os

OUT = os.path.dirname(os.path.abspath(__file__))
F = "C:/Windows/Fonts/arial.ttf"
FB = "C:/Windows/Fonts/arialbd.ttf"
S = 3  # escala para alta resolução


def font(sz, bold=False):
    return ImageFont.truetype(FB if bold else F, sz * S)


def box(d, x, y, w, h, title, lines=(), fill="#ffffff", outline="#1f2937", ts=14, ls=12):
    """ts e ls sao os tamanhos do titulo e das linhas, em unidades da tela.

    Telas mais largas precisam de fonte maior para manter o mesmo tamanho impresso, ja que a
    largura em centimetros no documento e fixa.
    """
    x, y, w, h = x * S, y * S, w * S, h * S
    d.rounded_rectangle([x, y, x + w, y + h], radius=8 * S, fill=fill, outline=outline, width=2 * S)
    ft = font(ts, True)
    fl = font(ls)
    passo = (ls + 4) * S
    total = (ts + 6) * S + len(lines) * passo
    cy = y + (h - total) / 2
    tw = d.textlength(title, font=ft)
    d.text((x + (w - tw) / 2, cy), title, font=ft, fill="#111827")
    cy += (ts + 8) * S
    for ln in lines:
        lw = d.textlength(ln, font=fl)
        d.text((x + (w - lw) / 2, cy), ln, font=fl, fill="#374151")
        cy += passo


def arrow(d, x1, y1, x2, y2, label=None):
    x1, y1, x2, y2 = x1 * S, y1 * S, x2 * S, y2 * S
    d.line([x1, y1, x2, y2], fill="#374151", width=2 * S)
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    L = 10 * S
    p1 = (x2 - L * math.cos(a - 0.4), y2 - L * math.sin(a - 0.4))
    p2 = (x2 - L * math.cos(a + 0.4), y2 - L * math.sin(a + 0.4))
    d.polygon([(x2, y2), p1, p2], fill="#374151")
    if label:
        fl = font(11)
        d.text(((x1 + x2) / 2 + 6 * S, (y1 + y2) / 2 - 8 * S), label, font=fl, fill="#4b5563")


def crop(img, m=12):
    from PIL import ImageChops
    bg = Image.new("RGB", img.size, "white")
    x0, y0, x1, y1 = ImageChops.difference(img, bg).getbbox()
    m *= S
    return img.crop((max(0, x0 - m), max(0, y0 - m), min(img.width, x1 + m), min(img.height, y1 + m)))


def canvas(w, h):
    img = Image.new("RGB", (w * S, h * S), "white")
    return img, ImageDraw.Draw(img)


# Figura: arquitetura em camadas
img, d = canvas(760, 470)
box(d, 230, 15, 300, 62, "antoptimization.client", ["Angular 18 · Leaflet · Chart.js"], fill="#eff6ff")
box(d, 230, 120, 300, 62, "AntOptimization.Server", ["ASP.NET Core Web API · SSE · SPA host"], fill="#f0fdf4")
box(d, 5, 230, 240, 62, "AntOptimization.IoC", ["Injeção de dependências"], fill="#f9fafb")
box(d, 260, 230, 240, 62, "AntOptimization.Services", ["Orquestração dos casos de uso"], fill="#fefce8")
box(d, 515, 230, 240, 62, "AntOptimization.Infrastructure", ["OSRM · EF Core · SQLite"], fill="#fdf4ff")
box(d, 230, 360, 300, 80, "AntOptimization.Domain", ["Modelos, DTOs, interfaces", "Algoritmos: ACO, NN, 2-Opt, GA, exatos"], fill="#fff7ed")
arrow(d, 380, 77, 380, 118, "HTTP / JSON / SSE")
arrow(d, 330, 182, 125, 228)
arrow(d, 380, 182, 380, 228)
arrow(d, 430, 182, 635, 228)
arrow(d, 380, 292, 380, 358)
arrow(d, 635, 292, 500, 358)
arrow(d, 125, 292, 260, 358)
crop(img).save(os.path.join(OUT, "fig_arquitetura.png"), dpi=(300, 300))

# Figura: fluxo do ACO
# Duas colunas em serpentina: inicializacao/construcao/melhor global a esquerda, evaporacao,
# deposito e fim a direita. A faixa superior e a margem esquerda ficam livres para o laco.
img, d = canvas(1000, 395)
COL_L, COL_R, BW, BH, DY, TOP = 55, 545, 400, 80, 100, 58
steps = [
    ("Inicialização", ["τ(i,j) = τ0 = 1 para todas as arestas"]),
    ("Construção das rotas", ["cada formiga escolhe a próxima cidade", "por roleta: τ^α · η^β, com η = 1/d"]),
    ("Atualização do melhor global", ["menor distância de caminho aberto"]),
    ("Evaporação", ["τ ← (1 − ρ) · τ"]),
    ("Depósito", ["cada formiga k: τ ← τ + Q / L_k"]),
]
for i, (t, ls) in enumerate(steps):
    col = COL_L if i < 3 else COL_R
    y = TOP + (i if i < 3 else i - 3) * DY
    box(d, col, y, BW, BH, t, ls, fill="#eff6ff" if i % 2 == 0 else "#f9fafb", ts=19, ls=16)
    if i in (0, 1, 3):
        arrow(d, col + BW / 2, y + BH, col + BW / 2, y + DY - 2)

# do melhor global (3a caixa da esquerda) para a evaporacao (topo da direita)
y3 = TOP + 2 * DY + BH / 2
d.line([(COL_L + BW) * S, y3 * S, (COL_R - 45) * S, y3 * S,
        (COL_R - 45) * S, (TOP + BH / 2) * S], fill="#374151", width=2 * S)
arrow(d, COL_R - 45, TOP + BH / 2, COL_R - 2, TOP + BH / 2)

# fim, abaixo do deposito
y_fim = TOP + 2 * DY
box(d, COL_R, y_fim, BW, 62, "Fim", ["melhor rota e curva de convergência"], fill="#f0fdf4", ts=19, ls=16)
arrow(d, COL_R + BW / 2, y_fim - DY + BH, COL_R + BW / 2, y_fim - 2, "parada")

# laco: do deposito, pela faixa superior e pela margem esquerda, de volta a construcao das rotas
y_dep = TOP + DY + BH / 2
y_cons = TOP + DY + BH / 2
d.line([(COL_R + BW) * S, y_dep * S, (COL_R + BW + 30) * S, y_dep * S,
        (COL_R + BW + 30) * S, 20 * S, 18 * S, 20 * S,
        18 * S, y_cons * S], fill="#374151", width=2 * S)
arrow(d, 18, y_cons, COL_L - 2, y_cons)
d.text((((COL_L + BW) / 2) * S, 26 * S), "próxima iteração", font=font(11), fill="#4b5563")
crop(img).save(os.path.join(OUT, "fig_aco.png"), dpi=(300, 300))

# Figura: pipeline do dataset
# Duas colunas em serpentina: 1-2-3 a esquerda, 4-5-6 a direita.
img, d = canvas(880, 280)
COL_L, COL_R, BW, BH, DY = 20, 470, 390, 72, 88
p = [
    ("1. Região e pontos", ["retângulo geográfico · N pontos com semente"]),
    ("2. Matriz de custos", ["OSRM ou Haversine (metros)"]),
    ("3. Extração de características", ["23 features da instância"]),
    ("4. Ótimo exato", ["força bruta (n ≤ 10) · Held-Karp (n ≤ 15)"]),
    ("5. Execuções do ACO", ["324 configurações × repetições"]),
    ("6. Persistência e exportação", ["SQLite · runs.csv · instances.csv · ZIP"]),
]
for i, (t, ls) in enumerate(p):
    col = COL_L if i < 3 else COL_R
    y = 12 + (i if i < 3 else i - 3) * DY
    box(d, col, y, BW, BH, t, ls, fill="#fff7ed" if i % 2 == 0 else "#f9fafb", ts=17, ls=14)
    if i in (0, 1, 3, 4):
        arrow(d, col + BW / 2, y + BH, col + BW / 2, y + DY - 2)
d.line([(COL_L + BW) * S, (12 + 2 * DY + BH / 2) * S, (COL_R - 40) * S, (12 + 2 * DY + BH / 2) * S,
        (COL_R - 40) * S, (12 + BH / 2) * S], fill="#374151", width=2 * S)
arrow(d, COL_R - 40, 12 + BH / 2, COL_R - 2, 12 + BH / 2)
crop(img).save(os.path.join(OUT, "fig_dataset.png"), dpi=(300, 300))
print("ok")
