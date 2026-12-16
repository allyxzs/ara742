# Changelog

## 1.0.1 — 2026-12-16

- Limpeza de falso positivo de secret scanning: os valores fictícios de demo/teste (Stripe/AWS/GitHub/senha/chave privada) agora são montados em runtime por concatenação, sem literal detectável no repositório; comportamento da demo idêntico. Aviso destacado no código e no README: nenhuma credencial real neste repo; chave real vazada deve ser revogada imediatamente.

## 1.0.0 — 2026-12-16

- Scanner local de segredos: 10 padrões conhecidos (AWS, GitHub, GitLab, Slack, Stripe, Google, JWT, chave privada) + senha/chave genérica por entropia de Shannon.
- Achados sempre mascarados, placeholders ignorados, veredito bloquear/liberar commit (exit 2).
- Interface portal detector de metais em 127.0.0.1:7420, CLI e API JSON.
