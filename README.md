# Agentes de IA (estudos)

Sistema multi-agente em Python: um **coordenador** recebe pedidos em linguagem natural e repassa ao agente especialista certo (agenda ou estudos). Cada agente usa o Claude com ferramentas escritas por mim.

## Como funciona

```
Você ──> Coordenador ──> Agente de agenda   (listar / marcar compromissos)
                    └──> Agente de estudos  (registrar / resumir estudos)
```

- **Ferramentas:** funções Python comuns. A IA só enxerga o nome, a descrição e os parâmetros e pede para usá-las. Quem executa é o meu código.
- **Laço do agente (`nucleo.py`):** a IA pede uma ferramenta, o código executa e devolve o resultado, e a IA decide o próximo passo, até responder. Há limite de passos para controlar custo, e erros de ferramenta voltam para a IA, que se adapta.
- **Coordenador:** para ele, cada agente é uma ferramenta (`falar_com_agente_agenda`, `falar_com_agente_estudos`). Um pedido com dois assuntos aciona os dois agentes.

## Exemplos

```
Você: Marque uma prova de inglês na quinta às 19h e registre que estudei inglês 30 minutos hoje
Coordenador: Prova marcada para quinta às 19h e 30 minutos de inglês registrados.
```

Se houver conflito de horário, a função da agenda recusa e o agente avisa em vez de sobrescrever.

## Tecnologias

Python, API da Anthropic (Claude Haiku 4.5), `python-dotenv`.

## Rodando localmente

```bash
python -m venv .venv
.venv\Scripts\activate
pip install anthropic python-dotenv
```

Crie um arquivo `.env` com sua chave (nunca suba esse arquivo):

```
ANTHROPIC_API_KEY=sua-chave-aqui
```

```bash
python coordenador.py
```

Para testar cada agente separado: `python agente_agenda.py` ou `python agente_estudos.py`.

## Próximos passos

- Agente de documentação com busca em várias etapas (RAG como ferramenta)
- Integração com Google Calendar
- Interface web