#!/usr/bin/env python3
"""Relatório comparativo de despesas por plano de contas: ano A x ano B.

Uso:
    python3 relatorio_comparativo.py entrada.json            # Markdown
    python3 relatorio_comparativo.py entrada.json --json     # JSON

Entrada (valores em módulo, isto é, despesa positiva):
{
  "rotulo_dados": "FICTICIO" ou "ERP",
  "empresas": ["nome1", ...],
  "atualizacao_base": "texto com a data/hora da última atualização",
  "periodo": {"ano_a": 2025, "ano_b": 2026, "mes_inicio": 1, "mes_fim": 11},
  "grupos": [{"codigo": "4.9", "nome": "...", "tipo": "fixo|variavel|investimento|a_confirmar",
              "ano_a_completo": n, "ano_a_mesmo_periodo": n, "ano_b_parcial": n,
              "fonte": "ferramenta e parâmetros"}]
}
A variação é sempre ano B contra o MESMO período do ano A (jan a mes_fim), para
comparar o que é comparável. O ano A completo aparece só como referência.
"""
import argparse
import json
import sys

TIPOS = {"fixo": "Fixo", "a_confirmar": "A confirmar", "variavel": "Variável", "investimento": "Investimento"}
ORDEM = ["fixo", "a_confirmar", "variavel", "investimento"]


def brl(v):
    s = f"{v:,.2f}"
    return "R$ " + s.replace(",", "X").replace(".", ",").replace("X", ".")


def pct(v):
    return f"{v:+.1f}".replace(".", ",") + "%"


def erro(msg):
    print(f"ERRO: {msg}", file=sys.stderr)
    sys.exit(2)


def variacao(b, a):
    """Variação percentual de b sobre a; None quando a base é zero."""
    return None if not a else (b / a - 1.0) * 100.0


def calcular(d):
    gs = d.get("grupos")
    if not gs:
        erro("nenhum grupo em 'grupos'.")
    for g in gs:
        for campo in ("codigo", "nome", "tipo", "ano_a_completo", "ano_a_mesmo_periodo", "ano_b_parcial", "fonte"):
            if campo not in g:
                erro(f"grupo sem o campo '{campo}': {g.get('codigo', '?')}")
        if g["tipo"] not in TIPOS:
            erro(f"tipo inválido em {g['codigo']}: use {', '.join(TIPOS)}")
        for campo in ("ano_a_completo", "ano_a_mesmo_periodo", "ano_b_parcial"):
            if g[campo] < 0:
                erro(f"{g['codigo']}: {campo} negativo. Informe a despesa em módulo.")
    linhas = []
    for g in gs:
        linhas.append({
            **g,
            "variacao_pct": variacao(g["ano_b_parcial"], g["ano_a_mesmo_periodo"]),
            "variacao_rs": g["ano_b_parcial"] - g["ano_a_mesmo_periodo"],
        })
    sub = {}
    for t in ORDEM:
        ls = [l for l in linhas if l["tipo"] == t]
        if ls:
            a_c = sum(l["ano_a_completo"] for l in ls)
            a_p = sum(l["ano_a_mesmo_periodo"] for l in ls)
            b_p = sum(l["ano_b_parcial"] for l in ls)
            sub[t] = {"ano_a_completo": a_c, "ano_a_mesmo_periodo": a_p, "ano_b_parcial": b_p,
                      "variacao_pct": variacao(b_p, a_p), "variacao_rs": b_p - a_p}
    tot_a_c = sum(l["ano_a_completo"] for l in linhas)
    tot_a_p = sum(l["ano_a_mesmo_periodo"] for l in linhas)
    tot_b = sum(l["ano_b_parcial"] for l in linhas)
    total = {"ano_a_completo": tot_a_c, "ano_a_mesmo_periodo": tot_a_p, "ano_b_parcial": tot_b,
             "variacao_pct": variacao(tot_b, tot_a_p), "variacao_rs": tot_b - tot_a_p}
    return {"linhas": linhas, "subtotais": sub, "total": total}


MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def md(d, r):
    p = d["periodo"]
    a, b, mi, mf = p["ano_a"], p["ano_b"], p.get("mes_inicio", 1), p["mes_fim"]
    jan_x = f"{MESES[mi-1]} a {MESES[mf-1]}"
    out = []
    if str(d.get("rotulo_dados", "")).upper().startswith("FICT"):
        out.append("> **DADOS FICTÍCIOS. Não são do Yzidro nem de nenhum cliente.**\n")
    emp = ", ".join(d.get("empresas", [])) or "[empresas não informadas]"
    out.append(f"**Empresas lidas:** {emp}. **Base atualizada em:** {d.get('atualizacao_base', '[não informado]')}.\n")
    out.append(f"## Despesas por plano de contas: {a} x {b}\n")
    out.append(f"Todos os valores [ERP]. A variação compara {b} ({jan_x}) com o mesmo período de {a}. O ano {a} completo aparece só como referência.\n")
    out.append(f"| Plano de contas | Tipo | {a} completo | {a} ({jan_x}) | {b} ({jan_x}) | Variação % | Variação R$ |")
    out.append("|---|---|---:|---:|---:|---:|---:|")
    for t in ORDEM:
        for l in [x for x in r["linhas"] if x["tipo"] == t]:
            v = "n/d" if l["variacao_pct"] is None else pct(l["variacao_pct"])
            out.append(f"| {l['codigo']} {l['nome']} | {TIPOS[t]} | {brl(l['ano_a_completo'])} | {brl(l['ano_a_mesmo_periodo'])} | {brl(l['ano_b_parcial'])} | {v} | {brl(l['variacao_rs'])} |")
        if t in r["subtotais"]:
            s = r["subtotais"][t]
            v = "n/d" if s["variacao_pct"] is None else pct(s["variacao_pct"])
            out.append(f"| **Subtotal {TIPOS[t].lower()}** | | **{brl(s['ano_a_completo'])}** | **{brl(s['ano_a_mesmo_periodo'])}** | **{brl(s['ano_b_parcial'])}** | **{v}** | **{brl(s['variacao_rs'])}** |")
    t = r["total"]
    v = "n/d" if t["variacao_pct"] is None else pct(t["variacao_pct"])
    out.append(f"| **Total das despesas listadas** | | **{brl(t['ano_a_completo'])}** | **{brl(t['ano_a_mesmo_periodo'])}** | **{brl(t['ano_b_parcial'])}** | **{v}** | **{brl(t['variacao_rs'])}** |\n")
    out.append("Fontes:")
    for l in r["linhas"][:1]:
        out.append(f"- {l['fonte']}")
    out.append("")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entrada")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    with open(args.entrada, encoding="utf-8") as f:
        d = json.load(f)
    r = calcular(d)
    print(json.dumps(r, ensure_ascii=False, indent=2) if args.json else md(d, r))


if __name__ == "__main__":
    main()
