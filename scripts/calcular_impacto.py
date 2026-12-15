#!/usr/bin/env python3
"""Calcula o impacto de reajuste salarial e mudança tributária nos gastos fixos.

Uso:
    python3 calcular_impacto.py entrada.json            # saída em Markdown
    python3 calcular_impacto.py entrada.json --json     # saída em JSON

Regras:
- Nenhum percentual é assumido. Se o reajuste for informado sem percentual
  (null), o script para com erro. Quem fornece a premissa é o usuário.
- Valores de entrada são despesas em módulo (positivos), 12 meses por categoria.
- Percentuais são em pontos percentuais: 5.0 significa 5%.
- Tudo que o script calcula é ESTIMATIVA; o que veio do ERP está em
  "mensal_base" e a premissa vem do bloco "premissas".
"""
import argparse
import json
import sys

MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def brl(v):
    s = f"{v:,.2f}"
    return "R$ " + s.replace(",", "X").replace(".", ",").replace("X", ".")


def pct(v):
    return f"{v:.2f}".replace(".", ",") + "%"


def erro(msg):
    print(f"ERRO: {msg}", file=sys.stderr)
    sys.exit(2)


def validar(dados):
    cats = dados.get("categorias")
    if not cats:
        erro("nenhuma categoria em 'categorias'.")
    for c in cats:
        for campo in ("nome", "grupo", "fonte", "mensal_base"):
            if campo not in c:
                erro(f"categoria sem o campo '{campo}': {c.get('nome', '?')}")
        m = c["mensal_base"]
        if len(m) != 12:
            erro(f"'{c['nome']}': mensal_base precisa de 12 valores (jan..dez), veio {len(m)}.")
        if any(v < 0 for v in m):
            erro(f"'{c['nome']}': valores negativos. Informe a despesa em módulo (positivo).")
    prem = dados.get("premissas")
    if prem is None:
        erro("bloco 'premissas' ausente. Pergunte as premissas ao usuário antes de calcular.")
    rj = prem.get("reajuste")
    if rj is not None:
        if rj.get("percentual") is None:
            erro("reajuste.percentual é null. Não assumo percentual: pergunte ao usuário.")
        if not (1 <= int(rj.get("vigencia_mes", 0)) <= 12):
            erro("reajuste.vigencia_mes precisa ser de 1 a 12.")
        if not rj.get("grupos_afetados"):
            erro("reajuste.grupos_afetados vazio: diga quais grupos recebem o reajuste.")
    nomes = {c["nome"] for c in cats}
    for r in prem.get("reforma", []) or []:
        if r.get("variacao_percentual") is None:
            erro(f"reforma '{r.get('categoria')}': variacao_percentual é null. Pergunte ao usuário.")
        if r.get("categoria") not in nomes:
            erro(f"reforma: categoria '{r.get('categoria')}' não existe em 'categorias'.")
        if not (1 <= int(r.get("vigencia_mes", 0)) <= 12):
            erro(f"reforma '{r.get('categoria')}': vigencia_mes precisa ser de 1 a 12.")


def calcular(dados):
    prem = dados["premissas"]
    usar_cresc = bool(prem.get("usar_crescimento_historico", False))
    rj = prem.get("reajuste")
    reformas = {r["categoria"]: r for r in (prem.get("reforma") or [])}

    linhas = []
    mensal_total_base = [0.0] * 12
    mensal_total_proj = [0.0] * 12

    for c in dados["categorias"]:
        base = [float(x) for x in c["mensal_base"]]
        total_base = sum(base)
        media = total_base / 12
        sazon = [(v / media) if media else 0.0 for v in base]

        ant = c.get("total_ano_anterior")
        if usar_cresc and c.get("crescimento_percentual") is not None:
            # crescimento já medido no relatório comparativo (mesmo período dos dois anos)
            g = float(c["crescimento_percentual"]) / 100.0
            nota_g = f"crescimento histórico {pct(g * 100)} (relatório comparativo, mesmo período dos dois anos)"
        elif usar_cresc and ant:
            g = total_base / float(ant) - 1.0
            nota_g = f"crescimento histórico {pct(g * 100)} = {brl(total_base)} / {brl(float(ant))} - 1"
        elif usar_cresc and not ant:
            g = 0.0
            nota_g = "SEM crescimento: ano anterior não informado [DADO AUSENTE]"
        else:
            g = 0.0
            nota_g = "crescimento histórico desligado pelo usuário"

        baseline = [v * (1 + g) for v in base]

        proj = list(baseline)
        fatores = []
        if rj and c["grupo"] in rj["grupos_afetados"]:
            f = 1 + float(rj["percentual"]) / 100
            ini = int(rj["vigencia_mes"]) - 1
            for i in range(ini, 12):
                proj[i] *= f
            fatores.append(("reajuste", float(rj["percentual"]), int(rj["vigencia_mes"])))
        if c["nome"] in reformas:
            r = reformas[c["nome"]]
            f = 1 + float(r["variacao_percentual"]) / 100
            ini = int(r["vigencia_mes"]) - 1
            for i in range(ini, 12):
                proj[i] *= f
            fatores.append(("reforma", float(r["variacao_percentual"]), int(r["vigencia_mes"])))

        for i in range(12):
            mensal_total_base[i] += baseline[i]
            mensal_total_proj[i] += proj[i]

        linhas.append({
            "nome": c["nome"],
            "grupo": c["grupo"],
            "fonte": c["fonte"],
            "rotulo_dado": c.get("rotulo", "ERP"),
            "total_periodo_base": total_base,
            "media_mensal_base": media,
            "indice_sazonal": sazon,
            "crescimento": g,
            "nota_crescimento": nota_g,
            "baseline_2027": sum(baseline),
            "projetado_2027": sum(proj),
            "delta": sum(proj) - sum(baseline),
            "fatores": fatores,
            "mensal_baseline": baseline,
            "mensal_projetado": proj,
            "pre_vigencia": None,
        })

    tot_base = sum(mensal_total_base)
    tot_proj = sum(mensal_total_proj)
    delta_mensal = [mensal_total_proj[i] - mensal_total_base[i] for i in range(12)]
    return {
        "linhas": linhas,
        "total_baseline_2027": tot_base,
        "total_projetado_2027": tot_proj,
        "delta_total": tot_proj - tot_base,
        "mensal_total_baseline": mensal_total_base,
        "mensal_total_projetado": mensal_total_proj,
        "delta_mensal": delta_mensal,
        "mes_maior_gasto": MESES[max(range(12), key=lambda i: mensal_total_proj[i])],
        "mes_maior_delta": MESES[max(range(12), key=lambda i: delta_mensal[i])],
    }


def relatorio_md(dados, res):
    out = []
    if str(dados.get("rotulo_dados", "")).upper().startswith("FICT"):
        out.append("> **DADOS FICTÍCIOS. Não são do Yzidro nem de nenhum cliente.**\n")
    pb = dados.get("periodo_base", {})
    out.append(f"**Período-base:** {pb.get('inicio', '?')} a {pb.get('fim', '?')} | **Ano projetado:** {pb.get('ano_alvo', 2027)}\n")

    out.append("## 1. Conta aberta por categoria\n")
    out.append("Legenda: [ERP] veio do Yzidro | [PREMISSA] informada pelo usuário | [ESTIMATIVA] calculada aqui\n")
    out.append("| Categoria | Período-base [ERP] | Linha de base 2027 [ESTIMATIVA] | Premissas aplicadas [PREMISSA] | Projetado 2027 [ESTIMATIVA] | Diferença |")
    out.append("|---|---:|---:|---|---:|---:|")
    for l in res["linhas"]:
        prem_txt = "; ".join(
            f"{nome} {pct(p)} a partir de {MESES[m-1]}" for nome, p, m in l["fatores"]
        ) or "nenhuma"
        out.append(
            f"| {l['nome']} | {brl(l['total_periodo_base'])} | {brl(l['baseline_2027'])} | {prem_txt} | {brl(l['projetado_2027'])} | {brl(l['delta'])} |"
        )
    out.append(
        f"| **Total** | {brl(sum(l['total_periodo_base'] for l in res['linhas']))} | {brl(res['total_baseline_2027'])} | | {brl(res['total_projetado_2027'])} | {brl(res['delta_total'])} |\n"
    )

    out.append("## 2. Contas para conferir\n")
    for l in res["linhas"]:
        out.append(f"**{l['nome']}** (fonte: {l['fonte']}; dado: {l['rotulo_dado']})")
        out.append(f"- Média mensal do período-base: {brl(l['total_periodo_base'])} / 12 = {brl(l['media_mensal_base'])}")
        out.append(f"- {l['nota_crescimento']}")
        out.append(f"- Linha de base 2027 = {brl(l['total_periodo_base'])} × (1 + {pct(l['crescimento'] * 100)}) = {brl(l['baseline_2027'])}")
        for nome, p, m in l["fatores"]:
            n = 13 - m
            fator = f"{(1 + p / 100):.4f}".replace(".", ",")
            out.append(
                f"- {nome}: {pct(p)} nos {n} meses de {MESES[m-1]} a dez (valor do mês × {fator})"
            )
        if l["fatores"]:
            out.append(f"- Projetado 2027 = {brl(l['projetado_2027'])}; diferença sobre a linha de base = {brl(l['delta'])}")
        out.append("")

    out.append("## 3. Mês a mês (total dos gastos fixos)\n")
    out.append("| Mês | Linha de base | Projetado | Diferença |")
    out.append("|---|---:|---:|---:|")
    for i in range(12):
        out.append(
            f"| {MESES[i]} | {brl(res['mensal_total_baseline'][i])} | {brl(res['mensal_total_projetado'][i])} | {brl(res['delta_mensal'][i])} |"
        )
    out.append("")
    maior = max(res["linhas"], key=lambda l: l["delta"])
    out.append("## 4. Pontos de partida para as 3 leituras\n")
    out.append(f"- Maior impacto: **{maior['nome']}**, {brl(maior['delta'])} de diferença.")
    out.append(f"- Mês de maior gasto projetado: **{res['mes_maior_gasto']}**; mês de maior diferença: **{res['mes_maior_delta']}**.")
    out.append("- O que revisar: veja o que ficou como [DADO AUSENTE] e confirme as premissas com o usuário.\n")
    out.append("_Simulação de planejamento, não é consultoria tributária. Valide com o contador._")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entrada")
    ap.add_argument("--json", action="store_true", help="saída em JSON")
    args = ap.parse_args()
    with open(args.entrada, encoding="utf-8") as f:
        dados = json.load(f)
    validar(dados)
    res = calcular(dados)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(relatorio_md(dados, res))


if __name__ == "__main__":
    main()
