#!/usr/bin/env python3
"""Cria a pasta de um novo problema e registra no README.

Uso:
    python novo.py <numero> <slug> <padrao> <dificuldade> [--lang py|cpp|cs|c|java]

Exemplo:
    python novo.py 1 two-sum 01 easy
    python novo.py 20 valid-parentheses pilha easy --lang cpp

<slug> é o final da URL do problema: leetcode.com/problems/<slug>/
<padrao> pode ser o número (01) ou parte do nome da pasta (pilha).
"""
import argparse
import sys
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
README = RAIZ / "README.md"
MARCADOR = "<!-- novos problemas entram acima desta linha -->"

EXTENSOES = {"py": "py", "cpp": "cpp", "cs": "cs", "c": "c", "java": "java"}
COMENTARIO = {"py": "#", "cpp": "//", "cs": "//", "c": "//", "java": "//"}
DIFICULDADES = {"easy": "Easy", "medium": "Medium", "hard": "Hard",
                "e": "Easy", "m": "Medium", "h": "Hard"}


def achar_pasta_padrao(padrao: str) -> Path:
    pastas = sorted(p for p in RAIZ.iterdir() if p.is_dir() and p.name[:2].isdigit())
    for p in pastas:
        if p.name.startswith(padrao.zfill(2) + "-") or padrao.lower() in p.name:
            return p
    nomes = "\n  ".join(p.name for p in pastas)
    sys.exit(f"Padrão '{padrao}' não encontrado. Opções:\n  {nomes}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Cria um novo problema do LeetCode")
    ap.add_argument("numero", type=int)
    ap.add_argument("slug")
    ap.add_argument("padrao")
    ap.add_argument("dificuldade", choices=list(DIFICULDADES))
    ap.add_argument("--lang", default="py", choices=list(EXTENSOES))
    a = ap.parse_args()

    pasta_padrao = achar_pasta_padrao(a.padrao)
    pasta = pasta_padrao / f"{a.numero:04d}-{a.slug}"
    if pasta.exists():
        sys.exit(f"Já existe: {pasta.relative_to(RAIZ)}")
    pasta.mkdir()

    url = f"https://leetcode.com/problems/{a.slug}/"
    titulo = a.slug.replace("-", " ").title()
    dif = DIFICULDADES[a.dificuldade]
    c = COMENTARIO[a.lang]

    (pasta / f"solucao.{EXTENSOES[a.lang]}").write_text(
        f"{c} {a.numero}. {titulo} ({dif})\n{c} {url}\n{c} Tempo: O(?)  Espaço: O(?)\n\n",
        encoding="utf-8",
    )
    modelo = (RAIZ / "templates" / "notas.md").read_text(encoding="utf-8")
    (pasta / "notas.md").write_text(
        modelo.replace("{{titulo}}", f"{a.numero}. {titulo}")
              .replace("{{url}}", url)
              .replace("{{dificuldade}}", dif)
              .replace("{{data}}", date.today().isoformat()),
        encoding="utf-8",
    )

    caminho = pasta.relative_to(RAIZ).as_posix()
    linha = (f"| {a.numero} | [{titulo}]({url}) | {dif} | {pasta_padrao.name[3:]} "
             f"| [solução]({caminho}/) | {date.today().isoformat()} | ❌ |\n")
    texto = README.read_text(encoding="utf-8")
    README.write_text(texto.replace(MARCADOR, linha + MARCADOR), encoding="utf-8")

    print(f"Criado: {caminho}/")
    print(f"Abra o problema: {url}")


if __name__ == "__main__":
    main()
