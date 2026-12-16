# ARA 742 — Scanner de Segredos

![demo](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="logo ARA 742">

**Chaves e senhas vazadas detectadas antes do commit — um portal detector de metais: cada arquivo passa pelo arco, e o portal apita quando acha metal (segredo).**

O ARA 742 varre texto — código, `.env`, arquivo de configuração — procurando segredos que não podem ir para o Git. São 10 padrões de provedores conhecidos (chave privada PEM, AWS, GitHub, GitLab, Slack, Stripe, Google, JWT, segredo da AWS e senha embutida em URL) mais uma regra genérica: atribuição de senha/chave cujo valor é longo e imprevisível pela **entropia de Shannon** (≥ 3,5 bits/caractere). Placeholders óbvios (`troque-esta-senha`, `${VAR}`, `os.environ[...]`) são ignorados e contados. Achados saem sempre **mascarados**, com veredito **bloquear commit** ou **liberar commit**. Só biblioteca padrão do Python, nada sai da máquina.


> ⚠️ **Aviso:** todos os segredos de exemplo/demo/teste deste projeto são **fictícios** e montados em runtime por concatenação — nenhuma credencial real existe neste repositório. Se uma chave **real** vazar em qualquer repo, **revogue-a imediatamente** no provedor; apagar a linha não basta, pois o histórico continua exposto.

![print do portal detector de metais](assets/print.png)

## Exemplo real (demo)

`./bin/ara742 demo` passa uma configuração fictícia pelo portal (nenhum valor é real; os valores são montados em runtime por concatenação, sem literal detectável neste repositório — `exemplo/config-exemplo.env` mostra só o formato):

```text
Scanner de Segredos — exemplo/config-exemplo.env (fictício) (9 linhas)
Veredito: bloquear commit · 5 segredo(s) · 1 placeholder(s) ignorado(s)

  [critica] linha 2 aws-access-key AKIA••••89 (entropia 4.12 bits/char)
      → desative a chave no IAM agora e crie outra; prefira papéis temporários
  [critica] linha 3 github-token ghp_••••JK (entropia 4.97 bits/char)
      → revogue o token no GitHub e gere outro com escopo mínimo e validade curta
  [critica] linha 4 stripe-secret sk_l••••90 (entropia 4.62 bits/char)
      → role a chave secreta no painel da Stripe imediatamente
  [critica] linha 8 chave-privada •••• (entropia 3.20 bits/char)
      → chave privada nunca vai para o Git: rotacione o par e guarde no cofre/SSH agent
  [alta] linha 5 segredo-generico X9!k••••R7 (entropia 4.17 bits/char)
      → mova para variável de ambiente/cofre e rotacione o valor

Antes de commitar: tire do arquivo, ponha no cofre/variável de ambiente, adicione ao .gitignore e ROTACIONE — segredo que já foi visto deve ser tratado como vazado.
```

![gráfico de segredos por tipo](assets/grafico.svg)

## Como rodar (CLI)

Requer Python 3.12+ (só biblioteca padrão).

```bash
./bin/ara742 demo                             # varredura determinística do exemplo
./bin/ara742 escanear .env                    # varre um arquivo (exit 2 se achar segredo)
git diff --cached | ./bin/ara742 escanear     # revista no que vai ser commitado
./bin/ara742 escanear --json config.env       # relatório em JSON (CI/pre-commit)
./bin/ara742 grafico assets/grafico.svg       # regenera o gráfico (determinístico)
./bin/ara742 serve                            # interface web local
```

Como gancho de pre-commit, basta o exit code: `2` quando há segredo, `0` quando está limpo.

## Se o portal apitar

1. Tire o segredo do arquivo e ponha em variável de ambiente ou cofre.
2. Adicione o arquivo ao `.gitignore`.
3. **Rotacione o valor** — segredo que já foi visto (commitado, colado, logado) deve ser tratado como vazado, mesmo depois de apagar a linha. Cada achado traz a recomendação específica do provedor.

> Varredura por padrões pega o formato conhecido e o genérico de alta entropia; um segredo com formato exótico pode passar. Combine com o secret scanning do seu provedor de Git.

## Interface web

`./bin/ara742 serve` abre o portal em <http://127.0.0.1:7420> (só localhost): o arco com colunas de luzes, a esteira embaixo levando os itens e o alarme vermelho quando algo é retido na revista. Cole o texto, passe pelo portal e veja os itens retidos ao lado.

## API JSON

| Rota | O que devolve |
|---|---|
| `GET /api/health` | `{"ok":true,"agente":"ara742","porta":7420}` |
| `GET /api/demo` | relatório completo da demo |
| `POST /api/escanear` | corpo `{"texto":"...","nome":".env"}` → relatório |

## Testes

```bash
make test    # unittest (14 testes: padrões, entropia, máscara, placeholders, demo/gráfico determinísticos, servidor)
make check   # testes + diff do gráfico + demo + exemplo (exit 2 esperado)
```

## Privacidade

Local e privado por desenho: servidor só em `127.0.0.1`, sem rede externa, sem CDN, sem telemetria, zero dependências. O texto varrido — que pode conter os próprios segredos — nunca sai da máquina, e o relatório só mostra valores mascarados.

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja [LICENSE](LICENSE).
