import json
import sys

from .core import escanear, grafico_svg, relatorio_demo, resumo_texto
from .server import PORTA, servir

VERSAO = "1.0.1"
USO = f"""ARA 742 — Scanner de Segredos (portal detector de metais)
Chaves e senhas vazadas detectadas antes do commit. Nada sai da máquina.

Uso:
  ara742 demo                    varredura determinística do exemplo fictício
  ara742 escanear [arquivo]      varre um arquivo (sem arquivo: stdin)
  ara742 escanear --json arq     relatório em JSON (exit 2 se achar segredo)
  ara742 grafico [arquivo]       gera o SVG dos achados da demo (ou stdout)
  ara742 serve                   interface web em http://127.0.0.1:{PORTA}
  ara742 --version | --help
"""


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("--help", "-h", "ajuda"):
        print(USO)
        return 0
    comando, resto = args[0], args[1:]
    if comando in ("--version", "-v"):
        print("ara742", VERSAO)
        return 0
    if comando == "demo":
        print(resumo_texto(relatorio_demo()), end="")
        return 0
    if comando == "grafico":
        if resto:
            with open(resto[0], "w", encoding="utf-8") as f:
                f.write(grafico_svg())
        else:
            print(grafico_svg(), end="")
        return 0
    if comando == "serve":
        servir()
        return 0
    if comando == "escanear":
        json_out = "--json" in resto
        resto = [a for a in resto if a != "--json"]
        if resto and resto[0] != "-":
            with open(resto[0], encoding="utf-8", errors="replace") as f:
                texto = f.read()
            nome = resto[0]
        else:
            texto, nome = sys.stdin.read(), "stdin"
        rel = escanear(texto, nome)
        print(json.dumps(rel, ensure_ascii=False, indent=2) if json_out
              else resumo_texto(rel), end="" if not json_out else "\n")
        return 2 if rel["achados"] else 0
    print("comando desconhecido:", comando, file=sys.stderr)
    print(USO)
    return 1
