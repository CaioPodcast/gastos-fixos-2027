#!/usr/bin/env python3
"""Escolhe a base de pessoal (folha do RH ou grupo 4.9 do financeiro) sem contar duas vezes.

Uso:
    python3 -I scripts/base_pessoal.py pessoal.json            # Markdown com o aviso
    python3 -I scripts/base_pessoal.py pessoal.json --json     # categorias prontas para calcular_impacto.py

Entrada (valores em módulo; null onde o MCP devolveu null):
{
  "financeiro_4_9": [12 valores mensais do grupo 4.9, na ordem do período-base],
  "folha": [12 itens {"proventos": n|null, "encargos_patronais": n|null,
                      "beneficios_patronais": n|null, "custo_total": n|null}]
}

Regra (sempre uma fonte só para o ano inteiro, nunca misturando meses):
- A folha só é usada se os 12 meses tiverem proventos, encargos, benefícios e custo total preenchidos,
  proventos maiores que zero e custo_total coerente com a soma (diferença de até 1%).
- Em qualquer outro caso (algum null, mês sem cobertura, soma incoerente), a base é o grupo 4.9
  e o aviso diz o motivo em linguagem simples.
- Com a folha completa, o grupo 4.9 sai da lista de fixos: ele já contém a folha e entrar junto
  contaria pessoal duas vezes. A comparação com o 4.9 vira só uma conferência (aviso se
  a diferença passar de 15%).
"""
import json
import sys

CAMPOS = ("proventos", "encargos_patronais", "beneficios_patronais", "custo_total")


def brl(v):
    s = f"{v:,.2f}"
    return "R$ " + s.replace(",", "X").replace(".", ",").replace("X", ".")


def erro(msg):
    print(f"ERRO: {msg}", file=sys.stderr)
    sys.exit(2)


def decidir(d):
    fin = d.get("financeiro_4_9")
    fol = d.get("folha")
    if not fin or len(fin) != 12:
        erro("financeiro_4_9 precisa ter 12 valores mensais (é a base de pessoal quando a folha não serve).")
    if any(v is None or v < 0 for v in fin):
        erro("financeiro_4_9 com valor ausente ou negativo: informe a despesa em módulo.")
    if not fol or len(fol) != 12:
        erro("folha precisa ter 12 itens, um por mês (use null nos campos sem dado).")

    motivos = []
    sem_dado = [i + 1 for i, m in enumerate(fol) if any(m.get(c) is None for c in CAMPOS)]
    if sem_dado:
        motivos.append(f"o RH do Yzidro não trouxe todos os campos (proventos, encargos, benefícios e custo total) em {len(sem_dado)} dos 12 meses")
    zerados = [i + 1 for i, m in enumerate(fol) if m.get("proventos") is not None and m["proventos"] <= 0]
    if zerados:
        motivos.append(f"a folha está zerada em {len(zerados)} mês(es), o que costuma ser falta de cobertura e não ausência de folha")
    incoerentes = []
    if not sem_dado:
        for i, m in enumerate(fol):
            soma = m["proventos"] + m["encargos_patronais"] + m["beneficios_patronais"]
            if m["custo_total"] and abs(soma - m["custo_total"]) / m["custo_total"] > 0.01:
                incoerentes.append(i + 1)
        if incoerentes:
            motivos.append(f"o custo total da folha não bate com a soma de proventos, encargos e benefícios em {len(incoerentes)} mês(es)")

    total_fin = sum(fin)
    if motivos:
        return {
            "modo": "financeiro_4_9",
            "base_total": total_fin,
            "categorias": [{"nome": "Despesas com pessoal (4.9)", "grupo": "pessoal", "rotulo": "ERP",
                            "fonte": "consultar_demonstrativo_financeiro, plano 4.9", "mensal_base": fin,
                            "crescimento_percentual": None}],
            "grupos_reajuste": ["pessoal"],
            "aviso": ("Aviso: " + "; ".join(motivos) + ". Por isso usei o total de despesas com pessoal do financeiro (grupo 4.9), "
                      "que tem os 12 meses. Ele já inclui o que a empresa pagou de pessoal; encargos e benefícios não aparecem separados."),
        }

    pr = [m["proventos"] for m in fol]
    en = [m["encargos_patronais"] for m in fol]
    be = [m["beneficios_patronais"] for m in fol]
    total_folha = sum(m["custo_total"] for m in fol)
    dif = (total_folha - total_fin) / total_fin * 100 if total_fin else None
    aviso = ("A folha do RH veio completa nos 12 meses, então usei proventos, encargos e benefícios separados e tirei o grupo 4.9 da lista de fixos "
             "para não contar pessoal duas vezes.")
    if dif is not None and abs(dif) > 15:
        aviso += (f" Conferência: o custo total da folha ({brl(total_folha)}) difere {dif:+.1f}% do grupo 4.9 do financeiro ({brl(total_fin)}). "
                  "Confirme com o financeiro o motivo (por exemplo, encargos pagos por guia lançada em outro grupo) antes de apresentar.")
    ref = "consultar_folha_mensal, analise=serie"
    return {
        "modo": "folha_completa",
        "base_total": total_folha,
        "categorias": [
            {"nome": "Folha: proventos", "grupo": "proventos", "rotulo": "ERP", "fonte": ref, "mensal_base": pr, "crescimento_percentual": None},
            {"nome": "Folha: encargos patronais", "grupo": "encargos", "rotulo": "ERP", "fonte": ref, "mensal_base": en, "crescimento_percentual": None},
            {"nome": "Folha: benefícios patronais", "grupo": "beneficios", "rotulo": "ERP", "fonte": ref, "mensal_base": be, "crescimento_percentual": None},
        ],
        "grupos_reajuste": ["proventos", "encargos"],
        "aviso": aviso + " O reajuste vale para proventos e encargos (que seguem o salário); benefícios só entram no reajuste se o usuário disser.",
    }


def main():
    if len(sys.argv) < 2:
        erro("uso: base_pessoal.py pessoal.json [--json]")
    with open(sys.argv[1], encoding="utf-8") as f:
        d = json.load(f)
    r = decidir(d)
    if "--json" in sys.argv:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print(f"**Base de pessoal: {r['modo']}** ({brl(r['base_total'])} no período-base)\n\n{r['aviso']}")


if __name__ == "__main__":
    main()
