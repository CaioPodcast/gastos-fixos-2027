#!/usr/bin/env python3
"""Roda o exemplo fictício de ponta a ponta e confere se os números fecham.

Uso (na pasta da skill):
    python3 -I scripts/autoteste.py              # só confere
    python3 -I scripts/autoteste.py --escrever   # confere e grava os exemplos em exemplo/

Ordem do fluxo: relatório 2025 x 2026 -> projeção 2027 -> pressão sobre o preço.
"""
import json
import os
import subprocess
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EX = os.path.join(RAIZ, "exemplo")
SC = os.path.join(RAIZ, "scripts")


def roda(script, *args):
    r = subprocess.run([sys.executable, "-I", os.path.join(SC, script), *args], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr)
        sys.exit(1)
    return r.stdout


def igual(a, b, tol=0.01):
    return abs(a - b) <= tol


def main():
    escrever = "--escrever" in sys.argv
    falhas = []

    def conf(nome, ok, detalhe=""):
        print(("OK    " if ok else "FALHA ") + nome + (f"  {detalhe}" if detalhe else ""))
        if not ok:
            falhas.append(nome)

    # 1. relatório comparativo
    ent_rel = os.path.join(EX, "entrada_relatorio_ficticia.json")
    rel = json.loads(roda("relatorio_comparativo.py", ent_rel, "--json"))
    d_rel = json.load(open(ent_rel, encoding="utf-8"))
    soma_b = sum(g["ano_b_parcial"] for g in d_rel["grupos"])
    soma_a = sum(g["ano_a_mesmo_periodo"] for g in d_rel["grupos"])
    conf("relatório: total 2026 = soma dos grupos", igual(rel["total"]["ano_b_parcial"], soma_b))
    conf("relatório: total 2025 (mesmo período) = soma dos grupos", igual(rel["total"]["ano_a_mesmo_periodo"], soma_a))
    conf("relatório: subtotais somam o total", igual(sum(s["ano_b_parcial"] for s in rel["subtotais"].values()), soma_b))
    for l in rel["linhas"]:
        esperado = (l["ano_b_parcial"] / l["ano_a_mesmo_periodo"] - 1) * 100
        conf(f"relatório: variação do grupo {l['codigo']}", igual(l["variacao_pct"], esperado, 1e-9), f"{l['variacao_pct']:.2f}%")

    # 2. projeção, com o crescimento vindo do relatório
    ent_proj = os.path.join(EX, "entrada_ficticia.json")
    d_proj = json.load(open(ent_proj, encoding="utf-8"))
    por_codigo = {l["codigo"]: l for l in rel["linhas"]}
    for c in d_proj["categorias"]:
        cod = c["nome"].split("(")[-1].rstrip(")")
        c["crescimento_percentual"] = por_codigo[cod]["variacao_pct"]
        ate_nov = sum(c["mensal_base"][:11])
        conf(f"projeção: jan a nov/2026 de {cod} bate com o relatório", igual(ate_nov, por_codigo[cod]["ano_b_parcial"]))
    tmp = tempfile.mkdtemp()
    ent_proj_final = os.path.join(tmp, "entrada_projecao.json")
    json.dump(d_proj, open(ent_proj_final, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    proj = json.loads(roda("calcular_impacto.py", ent_proj_final, "--json"))

    base_total = sum(sum(c["mensal_base"]) for c in d_proj["categorias"])
    rj = d_proj["premissas"]["reajuste"]
    esperado_base = 0.0
    esperado_proj = 0.0
    for c in d_proj["categorias"]:
        g = c["crescimento_percentual"] / 100
        for i, v in enumerate(c["mensal_base"]):
            b = v * (1 + g)
            p = b * (1 + rj["percentual"] / 100) if (c["grupo"] in rj["grupos_afetados"] and i + 1 >= rj["vigencia_mes"]) else b
            esperado_base += b
            esperado_proj += p
    conf("projeção: linha de base 2027 confere (conta independente)", igual(proj["total_baseline_2027"], esperado_base), f"R$ {proj['total_baseline_2027']:,.2f}")
    conf("projeção: projetado 2027 confere (conta independente)", igual(proj["total_projetado_2027"], esperado_proj), f"R$ {proj['total_projetado_2027']:,.2f}")
    conf("projeção: diferença = projetado - base", igual(proj["delta_total"], proj["total_projetado_2027"] - proj["total_baseline_2027"]))
    conf("projeção: soma dos 12 meses = total", igual(sum(proj["mensal_total_projetado"]), proj["total_projetado_2027"]))
    conf("projeção: base do período = soma dos meses de entrada", igual(sum(l["total_periodo_base"] for l in proj["linhas"]), base_total))

    # 3. pressão sobre o preço
    ent_preco = os.path.join(EX, "entrada_preco_ficticia.json")
    arq_proj = os.path.join(tmp, "saida_projecao.json")
    json.dump(proj, open(arq_proj, "w", encoding="utf-8"), ensure_ascii=False)
    pr = json.loads(roda("impacto_preco.py", ent_preco, "--projecao", arq_proj, "--json"))
    d_pr = json.load(open(ent_preco, encoding="utf-8"))
    t = d_pr["tributos"]
    aliq = (t["cbs_aliquota_pct"] + t["ibs_aliquota_pct"]) / 100
    rec, cmv = d_pr["base"]["receita_bruta"], d_pr["base"]["cmv"]
    novo = (rec - cmv * t["compras_com_credito_pct_cmv"] / 100) * aliq
    atual = rec * t["pis_cofins_atual_pct_receita"] / 100
    conf("preço: CBS+IBS líquidos conferem (conta independente)", igual(pr["cbs_ibs_liquido"], novo), f"R$ {pr['cbs_ibs_liquido']:,.2f}")
    conf("preço: variação de tributo = novo - atual", igual(pr["delta_tributo"], novo - atual))
    conf("preço: pressão = fixos + tributo + variável", igual(pr["pressao_total"], proj["delta_total"] + (novo - atual)))
    conf("preço: % sobre o preço = pressão / receita", igual(pr["pressao_sobre_preco_pct"], pr["pressao_total"] / rec * 100, 1e-9), f"{pr['pressao_sobre_preco_pct']:.3f}%")
    conf("preço: % sobre o custo = pressão / (CMV + fixos)", igual(pr["pressao_sobre_custo_pct"], pr["pressao_total"] / (cmv + proj["total_baseline_2027"]) * 100, 1e-9), f"{pr['pressao_sobre_custo_pct']:.3f}%")

    base_periodo = sum(l["total_periodo_base"] for l in proj["linhas"])
    conf("preço: variante com crescimento = projetado - período-base + tributo", igual(pr["pressao_com_crescimento"], proj["total_projetado_2027"] - base_periodo + (novo - atual)), f"{pr['pressao_com_crescimento_sobre_preco_pct']:.3f}% do preço")

    # 4. trava: premissa nula tem de dar erro (não assumo percentual)
    d_ruim = json.load(open(ent_proj, encoding="utf-8"))
    d_ruim["premissas"]["reajuste"]["percentual"] = None
    arq_ruim = os.path.join(tmp, "ruim.json")
    json.dump(d_ruim, open(arq_ruim, "w", encoding="utf-8"))
    r = subprocess.run([sys.executable, "-I", os.path.join(SC, "calcular_impacto.py"), arq_ruim], capture_output=True, text=True)
    conf("trava: reajuste sem percentual dá erro", r.returncode != 0)
    d_ruim2 = json.load(open(ent_preco, encoding="utf-8"))
    d_ruim2["tributos"]["pis_cofins_atual_pct_receita"] = None
    arq_ruim2 = os.path.join(tmp, "ruim2.json")
    json.dump(d_ruim2, open(arq_ruim2, "w", encoding="utf-8"))
    r = subprocess.run([sys.executable, "-I", os.path.join(SC, "impacto_preco.py"), arq_ruim2, "--projecao", arq_proj], capture_output=True, text=True)
    conf("trava: premissa tributária nula dá erro", r.returncode != 0)

    if escrever:
        abertura = roda("relatorio_comparativo.py", ent_rel)
        proj_md = roda("calcular_impacto.py", ent_proj_final)
        preco_md = roda("impacto_preco.py", ent_preco, "--projecao", arq_proj)
        pergunta = "\n**Quer que eu faça a projeção para 2027?**\n"
        with open(os.path.join(EX, "abertura_ficticia.md"), "w", encoding="utf-8") as f:
            f.write("# Exemplo da primeira resposta da skill (fluxo automático)\n\n"
                    "Ao carregar a skill, sem esperar pedido, ela confere o Yzidro MCP, lê o financeiro e responde assim. "
                    "Nada abaixo é do Yzidro: tudo é fictício.\n\n" + abertura + pergunta)
        with open(os.path.join(EX, "fluxo_completo_ficticio.md"), "w", encoding="utf-8") as f:
            f.write("# Exemplo do fluxo completo (dados fictícios)\n\n"
                    "Passo 1, relatório 2025 x 2026, projeção 2027 e pressão sobre o preço. "
                    "Rodado por `python3 -I scripts/autoteste.py --escrever`, que também confere se os números fecham.\n\n"
                    "---\n\n## Parte 1. Relatório comparativo\n\n" + abertura + pergunta +
                    "\n---\n\n## Parte 2. Projeção 2027 (o usuário aceitou e informou reajuste de 6% em maio, fictício)\n\n" + proj_md +
                    "\n\n---\n\n## Parte 3. Pressão sobre o preço\n\n" + preco_md + "\n")
        print("Exemplos gravados em exemplo/.")

    print()
    print("TUDO FECHA" if not falhas else f"{len(falhas)} FALHA(S): {falhas}")
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
