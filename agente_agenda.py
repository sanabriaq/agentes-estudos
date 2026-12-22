import json
from datetime import date
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic()
MODELO = "claude-haiku-4-5-20251001"
ARQUIVO = Path(__file__).parent / "agenda.json"

DIAS = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira",
        "sexta-feira", "sábado", "domingo"]


# ---------- Parte 1: as ferramentas (funções SUAS, código normal) ----------

def carregar() -> list[dict]:
    if not ARQUIVO.exists():
        return []
    return json.loads(ARQUIVO.read_text(encoding="utf-8"))


def salvar(compromissos: list[dict]):
    ARQUIVO.write_text(
        json.dumps(compromissos, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def listar_compromissos(data: str) -> str:
    do_dia = [c for c in carregar() if c["data"] == data]
    if not do_dia:
        return f"Nenhum compromisso em {data}."
    do_dia.sort(key=lambda c: c["hora"])
    return "\n".join(f"{c['hora']} - {c['titulo']}" for c in do_dia)


def marcar_compromisso(titulo: str, data: str, hora: str) -> str:
    compromissos = carregar()
    for c in compromissos:
        if c["data"] == data and c["hora"] == hora:
            return f"Conflito: já existe '{c['titulo']}' em {data} às {hora}."
    compromissos.append({"titulo": titulo, "data": data, "hora": hora})
    salvar(compromissos)
    return f"Marcado: {titulo} em {data} às {hora}."


FUNCOES = {
    "listar_compromissos": listar_compromissos,
    "marcar_compromisso": marcar_compromisso,
}

# ---------- Parte 2: a descrição das ferramentas (o que a IA enxerga) ----------

FERRAMENTAS = [
    {
        "name": "listar_compromissos",
        "description": "Lista os compromissos de um dia da agenda.",
        "input_schema": {
            "type": "object",
            "properties": {
                "data": {"type": "string", "description": "Data no formato AAAA-MM-DD"},
            },
            "required": ["data"],
        },
    },
    {
        "name": "marcar_compromisso",
        "description": (
            "Marca um novo compromisso na agenda. "
            "Falha se já existir outro no mesmo dia e hora."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "titulo": {"type": "string", "description": "Nome do compromisso"},
                "data": {"type": "string", "description": "Data no formato AAAA-MM-DD"},
                "hora": {"type": "string", "description": "Hora no formato HH:MM"},
            },
            "required": ["titulo", "data", "hora"],
        },
    },
]


# ---------- Parte 3: o laço do agente ----------

def rodar_agente(pedido: str) -> str:
    hoje = date.today()
    sistema = (
        f"Você é um assistente de agenda. Hoje é {DIAS[hoje.weekday()]}, "
        f"{hoje.isoformat()}. Use as ferramentas para consultar e marcar "
        "compromissos. Responda em português, de forma curta."
    )
    mensagens = [{"role": "user", "content": pedido}]

    for _ in range(6):  # limite de passos, para nunca rodar sem fim
        resposta = client.messages.create(
            model=MODELO,
            max_tokens=1024,
            system=sistema,
            tools=FERRAMENTAS,
            messages=mensagens,
        )

        # Sem pedido de ferramenta: a IA terminou, devolve o texto final
        if resposta.stop_reason != "tool_use":
            return "".join(b.text for b in resposta.content if b.type == "text")

        # Com pedido de ferramenta: guarda o que a IA disse e executa
        mensagens.append({"role": "assistant", "content": resposta.content})
        resultados = []
        for bloco in resposta.content:
            if bloco.type == "tool_use":
                print(f"  [ferramenta] {bloco.name} {bloco.input}")
                resultado = FUNCOES[bloco.name](**bloco.input)
                resultados.append({
                    "type": "tool_result",
                    "tool_use_id": bloco.id,
                    "content": resultado,
                })
        mensagens.append({"role": "user", "content": resultados})

    return "Parei: passos demais para um único pedido."


if __name__ == "__main__":
    print("Agente de agenda. Digite 'sair' para encerrar.")
    while True:
        pedido = input("\nVocê: ").strip()
        if pedido.lower() == "sair":
            break
        if not pedido:
            continue
        print("Agente:", rodar_agente(pedido))