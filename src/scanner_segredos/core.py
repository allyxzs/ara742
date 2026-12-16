"""Núcleo do ARA 742 — Scanner de Segredos.

Varre texto (código, .env, config) procurando chaves e senhas vazadas
antes do commit. Padrões conhecidos de provedores + atribuição genérica
de senha/chave julgada pela entropia de Shannon do valor. Achados saem
sempre mascarados; placeholders óbvios são ignorados (e contados).
"""
import math
import re
from collections import Counter

# (tipo, padrão, severidade, recomendação)
PADROES = [
    ("chave-privada", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----"),
     "critica", "chave privada nunca vai para o Git: rotacione o par e guarde no cofre/SSH agent"),
    ("aws-access-key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
     "critica", "desative a chave no IAM agora e crie outra; prefira papéis temporários"),
    ("github-token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b|\bgithub_pat_[A-Za-z0-9_]{22,}\b"),
     "critica", "revogue o token no GitHub e gere outro com escopo mínimo e validade curta"),
    ("gitlab-token", re.compile(r"\bglpat-[A-Za-z0-9_\-]{20,}\b"),
     "critica", "revogue o token no GitLab e gere outro com escopo mínimo"),
    ("slack-token", re.compile(r"\bxox[baprs]-[A-Za-z0-9\-]{10,}\b"),
     "alta", "revogue o token no Slack e reinstale o app com escopo mínimo"),
    ("stripe-secret", re.compile(r"\bsk_live_[A-Za-z0-9]{16,}\b"),
     "critica", "role a chave secreta no painel da Stripe imediatamente"),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b"),
     "alta", "restrinja a chave por API/referer no Google Cloud ou gere outra"),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\b"),
     "alta", "JWT vazado vale até expirar: invalide a sessão e encurte a validade"),
    ("aws-secret", re.compile(r"(?i)aws_secret_access_key\s*[:=]\s*[\"']?([A-Za-z0-9/+=]{40})"),
     "critica", "desative o par de chaves no IAM e migre para papéis temporários"),
    ("url-com-senha", re.compile(r"\b[a-z][a-z0-9+.-]*://[^/\s:@]+:([^/\s@]{4,})@"),
     "alta", "tire a senha da URL: use variável de ambiente e rotacione a senha do banco"),
]

GENERICO = re.compile(
    r"(?i)(?<![A-Za-z])(senha|password|passwd|secret|api[_-]?key|access[_-]?token|auth[_-]?token)\b"
    r"\s*[:=]\s*[\"']?([^\s\"']{8,})[\"']?"
)

PLACEHOLDERS = (
    "exemplo", "example", "placeholder", "troque", "sua-senha", "seu-token",
    "your-", "xxxx", "12345678", "senha123", "changeme", "mude-me", "${",
    "os.environ", "process.env", "getenv", "<", ">", "null", "none", "true",
    "false", "test", "fake", "dummy", "sample",
)


def entropia_shannon(texto: str) -> float:
    """Bits por caractere: senha aleatória fica perto de 4–5; palavra comum, abaixo de 3."""
    if not texto:
        return 0.0
    n = len(texto)
    return -sum((c / n) * math.log2(c / n) for c in Counter(texto).values())


def mascarar(valor: str) -> str:
    if len(valor) <= 8:
        return "••••"
    return f"{valor[:4]}••••{valor[-2:]}"


def _placeholder(valor: str) -> bool:
    baixo = valor.lower()
    return any(p in baixo for p in PLACEHOLDERS)


def escanear(texto: str, nome: str = "texto") -> dict:
    linhas = texto.split("\n")
    achados = []
    ignorados = 0
    for numero, linha in enumerate(linhas, start=1):
        ocupados = []  # intervalos já reivindicados por padrão específico
        for tipo, padrao, severidade, recomendacao in PADROES:
            for m in padrao.finditer(linha):
                valor = m.group(1) if m.groups() and m.group(1) else m.group(0)
                achados.append({
                    "tipo": tipo, "severidade": severidade, "linha": numero,
                    "mascarado": "••••" if tipo == "chave-privada" else mascarar(valor),
                    "entropia": round(entropia_shannon(valor), 2),
                    "recomendacao": recomendacao,
                })
                ocupados.append(m.span())
        for m in GENERICO.finditer(linha):
            if any(m.start() < fim and m.end() > ini for ini, fim in ocupados):
                continue  # já pego por um padrão específico
            valor = m.group(2)
            if _placeholder(valor):
                ignorados += 1
                continue
            ent = entropia_shannon(valor)
            # senha/chave de verdade: longa e imprevisível
            if len(valor) >= 12 and ent >= 3.5:
                achados.append({
                    "tipo": "segredo-generico", "severidade": "alta", "linha": numero,
                    "mascarado": mascarar(valor), "entropia": round(ent, 2),
                    "recomendacao": "mova para variável de ambiente/cofre e rotacione o valor",
                })
            elif len(valor) >= 8:
                ignorados += 1  # curto ou previsível demais: provavelmente não é segredo
    ordem = {"critica": 0, "alta": 1, "media": 2}
    achados.sort(key=lambda a: (ordem[a["severidade"]], a["linha"]))
    contagens = {}
    for a in achados:
        contagens[a["tipo"]] = contagens.get(a["tipo"], 0) + 1
    return {
        "nome": nome,
        "linhas": len(linhas),
        "total": len(achados),
        "contagens": contagens,
        "achados": achados,
        "ignorados": ignorados,
        "veredito": "bloquear commit" if achados else "liberar commit",
    }


# AVISO: todos os valores abaixo são FICTÍCIOS, montados em runtime por
# concatenação para não existirem como literal detectável neste repositório.
# Nenhuma credencial real pertence a este repo. Se uma chave REAL vazar,
# revogue-a imediatamente no provedor — apagar a linha não basta.
def _montar(*partes: str) -> str:
    return "".join(partes)

TEXTO_DEMO = "\n".join([
    _montar('# confi', 'g fictí', 'cia da ', 'demo — ', 'nenhum ', 'valor r', 'eal'),
    _montar('AWS_ACC', 'ESS_KEY', '_ID=AKI', 'AEXEMPL', 'O123456', '789'),
    _montar('GITHUB_', 'TOKEN=g', 'hp_EXEM', 'PLOfict', 'icio123', '4567890', 'abcdEFG', 'HIJK'),
    _montar('STRIPE_', 'KEY=sk_', 'live_EX', 'EMPLOfi', 'cticio1', '2345678', '90'),
    _montar('DB_PASS', 'WORD=X9', '!kQ2#mZ', '8$pL4&v', 'R7'),
    _montar('SENHA=t', 'roque-e', 'sta-sen', 'ha'),
    _montar('API_URL', '=https:', '//api.e', 'xemplo.', 'com.br'),
    _montar('-----BE', 'GIN PRI', 'VATE KE', 'Y-----'),
]) + "\n"


def relatorio_demo() -> dict:
    return escanear(TEXTO_DEMO, "exemplo/config-exemplo.env (fictício)")


def resumo_texto(rel: dict) -> str:
    partes = [
        f"Scanner de Segredos — {rel['nome']} ({rel['linhas']} linhas)",
        f"Veredito: {rel['veredito']} · {rel['total']} segredo(s) · "
        f"{rel['ignorados']} placeholder(s) ignorado(s)",
        "",
    ]
    if not rel["achados"]:
        partes.append("Nenhum segredo encontrado. Pode commitar (o portal apitou nada).")
    for a in rel["achados"]:
        partes.append(
            f"  [{a['severidade']}] linha {a['linha']} {a['tipo']} "
            f"{a['mascarado']} (entropia {a['entropia']:.2f} bits/char)"
        )
        partes.append(f"      → {a['recomendacao']}")
    if rel["achados"]:
        partes.append("")
        partes.append("Antes de commitar: tire do arquivo, ponha no cofre/variável de "
                      "ambiente, adicione ao .gitignore e ROTACIONE — segredo que já "
                      "foi visto deve ser tratado como vazado.")
    return "\n".join(partes) + "\n"


def grafico_svg() -> str:
    rel = relatorio_demo()
    itens = sorted(rel["contagens"].items())
    maximo = max([n for _, n in itens] + [1])
    altura = 120 + 42 * len(itens)
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="760" height="{altura}" viewBox="0 0 760 {altura}">',
        f'<rect width="760" height="{altura}" fill="#191410"/>',
        '<text x="36" y="44" font-family="sans-serif" font-size="22" font-weight="bold" fill="#f5ead6">ARA 742 · segredos da demo por tipo</text>',
        f'<text x="36" y="70" font-family="sans-serif" font-size="14" fill="#c9b48f">{rel["nome"]} · {rel["total"]} achados · {rel["veredito"]}</text>',
    ]
    y = 96
    for tipo, n in itens:
        partes.append(f'<text x="36" y="{y + 16}" font-family="sans-serif" font-size="15" fill="#f5ead6">{tipo}</text>')
        partes.append(f'<rect x="250" y="{y}" width="420" height="20" rx="4" fill="#2e261c"/>')
        partes.append(f'<rect x="250" y="{y}" width="{round(n / maximo * 420)}" height="20" rx="4" fill="#d64541"/>')
        partes.append(f'<text x="684" y="{y + 16}" font-family="sans-serif" font-size="15" font-weight="bold" fill="#d64541">{n}</text>')
        y += 42
    partes.append(f'<text x="36" y="{altura - 16}" font-family="sans-serif" font-size="12" fill="#c9b48f">valores sempre mascarados · placeholders ignorados · nada sai da máquina</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
