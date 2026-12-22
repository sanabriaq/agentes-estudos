import json
from datetime import date
from pathlib import Path

from nucleo import rodar_agente

ARQUIVO = Path(__file__).parent / "agenda.json"

DIAS = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira",
        "sexta-feira", "sábado", "domingo"]


# ---------- Ferramentas (funções suas) ----------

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


# ---------- O agente ----------

def agente_agenda(pedido: str) -> str:
    hoje = date.today()
    sistema = (
        f"Você é um assistente de agenda. Hoje é {DIAS[hoje.weekday()]}, "
        f"{hoje.isoformat()}. Use as ferramentas para consultar e marcar "
        "compromissos. Responda em português, de forma curta."
    )
    return rodar_agente(sistema, FERRAMENTAS, FUNCOES, pedido)


if __name__ == "__main__":
    print("Agente de agenda. Digite 'sair' para encerrar.")
    while True:
        pedido = input("\nVocê: ").strip()
        if pedido.lower() == "sair":
            break
        if not pedido:
            continue
        print("Agente:", agente_agenda(pedido))