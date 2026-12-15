#!/usr/bin/env python3
"""Gera demo/demo.gif (cerca de 25 s) só com o exemplo fictício da pasta exemplo/.

Uso (na pasta da skill):  python3 -I demo/gerar_demo.py
Precisa do Pillow (pip install pillow). Nenhum dado real é lido: os números vêm de
exemplo/entrada_relatorio_ficticia.json, passados por scripts/relatorio_comparativo.py.
"""
import json
import os
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 960, 540
FD = "/usr/share/fonts/truetype/dejavu/"
F = lambda n, s: ImageFont.truetype(FD + n, s)
f_t, f_b, f_s, f_bb, f_sm = F("DejaVuSans-Bold.ttf", 26), F("DejaVuSans.ttf", 19), F("DejaVuSans.ttf", 15), F("DejaVuSans-Bold.ttf", 17), F("DejaVuSans.ttf", 13)
BG, CARD, TXT, MUT, OK, ACC, WARN = (17, 24, 39), (31, 41, 55), (243, 244, 246), (156, 163, 175), (52, 211, 153), (96, 165, 250), (251, 191, 36)


def brl0(v):
    return "R$ " + f"{v:,.0f}".replace(",", ".")


def dados():
    ent = os.path.join(RAIZ, "exemplo", "entrada_relatorio_ficticia.json")
    out = subprocess.run([sys.executable, "-I", os.path.join(RAIZ, "scripts", "relatorio_comparativo.py"), ent, "--json"],
                         capture_output=True, text=True, check=True).stdout
    return json.load(open(ent, encoding="utf-8")), json.loads(out)


def base(titulo):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 64], fill=CARD)
    d.text((28, 16), titulo, font=f_t, fill=TXT)
    # selo fixo, em todos os quadros
    d.rounded_rectangle([W - 262, 14, W - 24, 50], radius=18, fill=WARN)
    d.text((W - 246, 21), "DADOS FICTÍCIOS", font=f_bb, fill=(17, 24, 39))
    d.text((28, H - 30), "Exemplo com dados fictícios: nenhum número é do Yzidro nem de algum cliente.", font=f_sm, fill=MUT)
    return im, d


def cena_carga(p):
    im, d = base("gastos-fixos-2027")
    d.text((60, 130), "Carregando a skill gastos-fixos-2027.skill", font=f_b, fill=TXT)
    d.rounded_rectangle([60, 190, W - 60, 214], radius=12, fill=CARD)
    d.rounded_rectangle([60, 190, 60 + int((W - 120) * p), 214], radius=12, fill=ACC)
    d.text((60, 240), f"{int(p * 100)}%", font=f_s, fill=MUT)
    if p >= 1:
        d.text((60, 290), "Pronta. Sem esperar pedido, ela vai conferir o Yzidro MCP.", font=f_b, fill=OK)
    return im


def cena_mcp(n, emp, atual):
    im, d = base("Passo 0: validando o Yzidro MCP")
    linhas = ["Procurando as ferramentas do Yzidro MCP nesta IA",
              "Yzidro MCP conectado (leitura somente)",
              "Acesso ao financeiro confirmado",
              f"Empresas lidas: {emp}",
              f"Base atualizada em: {atual}"]
    y = 110
    for i, t in enumerate(linhas[:n]):
        feito = i < n - 1 or n == len(linhas)
        d.text((60, y), "✔" if feito else "…", font=f_b, fill=OK if feito else ACC)
        d.text((100, y), t, font=f_b, fill=TXT)
        y += 58
    return im


def cena_tabela(dd, rel, n, tot):
    p = dd["periodo"]
    im, d = base(f"Despesas por plano de contas: {p['ano_a']} x {p['ano_b']}")
    xs = [28, 400, 580, 770]
    cab = ["Plano de contas", f"{p['ano_a']} (jan a nov)", f"{p['ano_b']} (jan a nov)", "Variação"]
    d.text((xs[0], 78), cab[0], font=f_bb, fill=MUT)
    for x, c in zip(xs[1:], cab[1:]):
        d.text((x, 78), c, font=f_bb, fill=MUT)
    y = 112
    for l in rel["linhas"][:n]:
        v = l["variacao_pct"]
        cor = OK if v <= 0 else (WARN if v < 15 else (248, 113, 113))
        d.text((xs[0], y), f"{l['codigo']} {l['nome']}"[:34], font=f_s, fill=TXT)
        d.text((xs[1], y), brl0(l["ano_a_mesmo_periodo"]), font=f_s, fill=TXT)
        d.text((xs[2], y), brl0(l["ano_b_parcial"]), font=f_s, fill=TXT)
        d.text((xs[3], y), f"{v:+.1f}%".replace(".", ","), font=f_bb, fill=cor)
        y += 33
    if tot:
        t = rel["total"]
        d.line([28, y + 2, W - 28, y + 2], fill=MUT)
        d.text((xs[0], y + 10), "Total das despesas listadas", font=f_bb, fill=TXT)
        d.text((xs[1], y + 10), brl0(t["ano_a_mesmo_periodo"]), font=f_bb, fill=TXT)
        d.text((xs[2], y + 10), brl0(t["ano_b_parcial"]), font=f_bb, fill=TXT)
        d.text((xs[3], y + 10), f"{t['variacao_pct']:+.1f}%".replace(".", ","), font=f_bb, fill=WARN)
    d.text((W - 560, H - 54), "Em um cliente real, cada valor leva a etiqueta [ERP] · variação sobre o mesmo período", font=f_sm, fill=MUT)
    return im


def cena_pergunta(n, cursor):
    im, d = base("Pergunta da skill")
    d.text((60, 110), "Relatório entregue. Próximo passo:", font=f_b, fill=MUT)
    d.rounded_rectangle([60, 170, W - 60, 300], radius=18, fill=CARD)
    txt = "Quer que eu faça a projeção para 2027?"
    d.text((90, 218), txt[:n] + ("▌" if cursor else ""), font=f_t, fill=TXT)
    if n >= len(txt):
        d.text((60, 340), "Se sim: reajuste informado por você + CBS/IBS de fonte oficial", font=f_b, fill=ACC)
        d.text((60, 380), "+ pressão estimada sobre o preço. Simulação de planejamento:", font=f_b, fill=ACC)
        d.text((60, 420), "valide com o contador.", font=f_b, fill=ACC)
    return im


def main():
    dd, rel = dados()
    emp = dd["empresas"][0]
    atual = dd["atualizacao_base"]
    quadros, dur = [], []

    def add(im, ms):
        quadros.append(im)
        dur.append(ms)

    for i in range(0, 11):
        add(cena_carga(i / 10), 250)
    add(cena_carga(1.0), 1200)
    for n in range(1, 6):
        add(cena_mcp(n, emp, atual), 900)
    add(cena_mcp(5, emp, atual), 1500)
    nl = len(rel["linhas"])
    for n in range(1, nl + 1):
        add(cena_tabela(dd, rel, n, False), 700)
    add(cena_tabela(dd, rel, nl, True), 4500)
    txt = "Quer que eu faça a projeção para 2027?"
    for n in range(0, len(txt) + 1, 2):
        add(cena_pergunta(n, True), 90)
    for k in range(6):
        add(cena_pergunta(len(txt), k % 2 == 0), 450)
    add(cena_pergunta(len(txt), True), 2500)
    total = sum(dur) / 1000
    assert total <= 30, f"demo com {total:.1f}s, passou de 30s"
    pal = [q.convert("P", palette=Image.ADAPTIVE, colors=64) for q in quadros]
    saida = os.path.join(RAIZ, "demo", "demo.gif")
    pal[0].save(saida, save_all=True, append_images=pal[1:], duration=dur, loop=0, optimize=True, disposal=1)
    print(f"{saida}: {total:.1f}s, {len(quadros)} quadros, {os.path.getsize(saida) / 1024:.0f} KB")


if __name__ == "__main__":
    main()
