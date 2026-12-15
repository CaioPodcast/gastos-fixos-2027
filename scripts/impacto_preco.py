#!/usr/bin/env python3
"""Estima a pressão sobre o preço (custo) em 2027: gastos fixos + troca PIS/Cofins por CBS/IBS.

Uso:
    python3 impacto_preco.py preco.json --projecao saida_projecao.json   # Markdown
    python3 impacto_preco.py preco.json --projecao saida_projecao.json --json

`saida_projecao.json` é a saída de `calcular_impacto.py entrada.json --json`.

Entrada (percentuais em pontos percentuais: 10.4 significa 10,4%):
{
  "rotulo_dados": "FICTICIO" ou "ERP",
  "base": {"receita_bruta": n, "cmv": n, "fonte": "..."},         # [ERP], 12 meses do período-base
  "tributos": {
     "cbs_aliquota_pct": 10.4, "cbs_fonte": "norma, ano e link oficial",   # fonte oficial, nunca de memória
     "ibs_aliquota_pct": 0.1,  "ibs_fonte": "norma, ano e link oficial",
     "ano_aliquotas": 2027,
     "pis_cofins_atual_pct_receita": n,        # [PREMISSA] carga líquida efetiva hoje, % da receita
     "compras_com_credito_pct_cmv": n          # [PREMISSA] % do CMV que gera crédito de CBS/IBS
  },
  "custo_variavel_variacao_pct": null          # [PREMISSA] opcional; null = não estimado
}
O script recusa a conta se alguma premissa obrigatória for null: não assumo valor.

Simplificações (declaradas no relatório): a receita bruta é usada como base de cálculo; o crédito
incide sobre a parcela do CMV informada; ICMS/ISS seguem em vigor em 2027 e não entram.
"""
import argparse
import json
import sys


def brl(v):
    s = f"{v:,.2f}"
    return "R$ " + s.replace(",", "X").replace(".", ",").replace("X", ".")


def pct(v, casas=2):
    return f"{v:.{casas}f}".replace(".", ",") + "%"


def erro(msg):
    print(f"ERRO: {msg}", file=sys.stderr)
    sys.exit(2)


OBRIG = ["cbs_aliquota_pct", "cbs_fonte", "ibs_aliquota_pct", "ibs_fonte", "ano_aliquotas",
         "pis_cofins_atual_pct_receita", "compras_com_credito_pct_cmv"]


def calcular(d, proj):
    b = d.get("base") or erro("bloco 'base' ausente.")
    t = d.get("tributos") or erro("bloco 'tributos' ausente.")
    for c in ("receita_bruta", "cmv"):
        if b.get(c) is None or b[c] <= 0:
            erro(f"base.{c} ausente ou zero. Esse número vem do ERP (DRE).")
    for c in OBRIG:
        if t.get(c) is None:
            erro(f"tributos.{c} é null. Alíquotas vêm de fonte oficial (com citação) e as demais premissas vêm do usuário.")
    if not (0 <= t["compras_com_credito_pct_cmv"] <= 100):
        erro("compras_com_credito_pct_cmv precisa estar entre 0 e 100.")

    rec, cmv = float(b["receita_bruta"]), float(b["cmv"])
    aliq = (float(t["cbs_aliquota_pct"]) + float(t["ibs_aliquota_pct"])) / 100.0
    compras_cred = cmv * float(t["compras_com_credito_pct_cmv"]) / 100.0

    debito = rec * aliq
    credito = compras_cred * aliq
    novo = debito - credito
    atual = rec * float(t["pis_cofins_atual_pct_receita"]) / 100.0
    delta_trib = novo - atual

    fixos_base = float(proj["total_baseline_2027"])
    delta_fixos = float(proj["delta_total"])
    # delta_fixos = o que reajuste e demais premissas acrescentam sobre a linha de base de 2027

    cv = d.get("custo_variavel_variacao_pct")
    delta_var = cmv * float(cv) / 100.0 if cv is not None else 0.0

    pressao = delta_fixos + delta_trib + delta_var
    custo_base = cmv + fixos_base
    sens = cmv * 0.10 * aliq  # efeito de +10 p.p. de compras com crédito

    # variante: inclui também o crescimento histórico dos fixos (projetado 2027 contra o período-base)
    delta_fixos_cresc = float(proj["total_projetado_2027"]) - sum(float(l["total_periodo_base"]) for l in proj["linhas"])
    pressao_cresc = delta_fixos_cresc + delta_trib + delta_var

    return {
        "receita_bruta": rec, "cmv": cmv, "fixos_base": fixos_base,
        "aliquota_cbs_ibs_pct": aliq * 100, "compras_creditaveis": compras_cred,
        "cbs_ibs_debito": debito, "cbs_ibs_credito": credito, "cbs_ibs_liquido": novo,
        "pis_cofins_atual": atual, "delta_tributo": delta_trib,
        "delta_fixos": delta_fixos, "delta_variavel": delta_var,
        "custo_variavel_informado": cv is not None,
        "pressao_total": pressao, "custo_base": custo_base,
        "pressao_sobre_custo_pct": pressao / custo_base * 100,
        "pressao_sobre_preco_pct": pressao / rec * 100,
        "sensibilidade_10pp_credito": sens,
        "delta_fixos_com_crescimento": delta_fixos_cresc,
        "pressao_com_crescimento": pressao_cresc,
        "pressao_com_crescimento_sobre_preco_pct": pressao_cresc / rec * 100,
    }


def md(d, r, proj):
    t = d["tributos"]
    out = []
    if str(d.get("rotulo_dados", "")).upper().startswith("FICT"):
        out.append("> **DADOS FICTÍCIOS. Não são do Yzidro nem de nenhum cliente.**\n")
    out.append("## Pressão estimada sobre o preço em 2027\n")
    out.append("Legenda: [ERP] veio do Yzidro | [PREMISSA] informada pelo usuário | [ESTIMATIVA] calculada aqui | [OFICIAL] alíquota de fonte oficial\n")
    out.append("**Alíquotas usadas [OFICIAL]**\n")
    out.append(f"- CBS {pct(t['cbs_aliquota_pct'], 1)} ({t['ano_aliquotas']}). Fonte: {t['cbs_fonte']}")
    out.append(f"- IBS {pct(t['ibs_aliquota_pct'], 1)} ({t['ano_aliquotas']}). Fonte: {t['ibs_fonte']}\n")
    out.append("**Conta aberta**\n")
    out.append("| Item | Conta | Valor |")
    out.append("|---|---|---:|")
    out.append(f"| Receita bruta [ERP] | {d['base'].get('fonte', 'DRE')} | {brl(r['receita_bruta'])} |")
    out.append(f"| CMV [ERP] | {d['base'].get('fonte', 'DRE')} | {brl(r['cmv'])} |")
    out.append(f"| Compras que geram crédito [PREMISSA] | {brl(r['cmv'])} × {pct(t['compras_com_credito_pct_cmv'], 1)} | {brl(r['compras_creditaveis'])} |")
    out.append(f"| CBS + IBS sobre vendas [ESTIMATIVA] | {brl(r['receita_bruta'])} × {pct(r['aliquota_cbs_ibs_pct'], 1)} | {brl(r['cbs_ibs_debito'])} |")
    out.append(f"| (-) Crédito sobre compras [ESTIMATIVA] | {brl(r['compras_creditaveis'])} × {pct(r['aliquota_cbs_ibs_pct'], 1)} | {brl(r['cbs_ibs_credito'])} |")
    out.append(f"| CBS + IBS líquidos [ESTIMATIVA] | débito - crédito | {brl(r['cbs_ibs_liquido'])} |")
    out.append(f"| PIS/Cofins que paga hoje [PREMISSA] | {brl(r['receita_bruta'])} × {pct(t['pis_cofins_atual_pct_receita'])} | {brl(r['pis_cofins_atual'])} |")
    out.append(f"| **Variação de tributo** [ESTIMATIVA] | CBS+IBS líquidos - PIS/Cofins | **{brl(r['delta_tributo'])}** |")
    out.append(f"| **Variação dos gastos fixos** [ESTIMATIVA] | projeção: reajuste e premissas sobre a linha de base | **{brl(r['delta_fixos'])}** |")
    if r["custo_variavel_informado"]:
        out.append(f"| Variação do custo variável [PREMISSA] | {brl(r['cmv'])} × {pct(d['custo_variavel_variacao_pct'])} | {brl(r['delta_variavel'])} |")
    else:
        out.append("| Variação do custo variável | não informada pelo usuário; **não estimada** | R$ 0,00 |")
    out.append(f"| **Pressão total** [ESTIMATIVA] | soma das variações | **{brl(r['pressao_total'])}** |\n")
    out.append("**Impacto percentual [ESTIMATIVA]**\n")
    out.append(f"- Sobre o custo: {brl(r['pressao_total'])} / {brl(r['custo_base'])} (CMV + gastos fixos da linha de base) = **{pct(r['pressao_sobre_custo_pct'])}**")
    out.append(f"- Sobre o preço, para manter o mesmo resultado em reais: {brl(r['pressao_total'])} / {brl(r['receita_bruta'])} (receita) = **{pct(r['pressao_sobre_preco_pct'])}**")
    out.append(f"- Variante com o crescimento histórico dos gastos fixos incluído: a variação dos fixos passa a {brl(r['delta_fixos_com_crescimento'])} (projetado 2027 contra o período-base), a pressão total a {brl(r['pressao_com_crescimento'])} e o impacto sobre o preço a **{pct(r['pressao_com_crescimento_sobre_preco_pct'])}**.")
    out.append(f"- Sensibilidade: cada +10 pontos percentuais de compras com crédito reduzem a pressão em cerca de {brl(r['sensibilidade_10pp_credito'])}.\n")
    out.append("**Limites desta estimativa**\n")
    out.append("- É estimativa de planejamento, não precificação fechada: o preço de cada produto depende de alíquota por item (reduções, regimes específicos), crédito real e concorrência.")
    out.append("- A receita bruta foi usada como base de cálculo e o crédito vem da premissa informada; ICMS e ISS seguem em vigor em 2027 e ficaram de fora.")
    out.append("- Conferir se a empresa está no regime regular ou no Simples Nacional: a conta acima vale para o regime regular.\n")
    out.append("_Simulação de planejamento, não é consultoria tributária. Valide com o contador._")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entrada")
    ap.add_argument("--projecao", required=True, help="JSON gerado por calcular_impacto.py --json")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    with open(args.entrada, encoding="utf-8") as f:
        d = json.load(f)
    with open(args.projecao, encoding="utf-8") as f:
        proj = json.load(f)
    r = calcular(d, proj)
    print(json.dumps(r, ensure_ascii=False, indent=2) if args.json else md(d, r, proj))


if __name__ == "__main__":
    main()
