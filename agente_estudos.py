import json
from datetime import date, timedelta
from pathlib import Path

from nucleo import rodar_agente

ARQUIVO = Path(__file__).parent / "estudos.json"

DIAS = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira",
        "sexta-feira", "sábado", "domingo"]


# ---------- Ferramentas (funções suas) ----------

def carregar() -> list[dict]:
    if not ARQUIVO.exists():
        return []
    return json.loads(ARQUIVO.read_text(encoding="utf-8"))


def salvar(registros: list[dict]):
    ARQUIVO.write_text(
        json.dumps(registros, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def registrar_estudo(assunto: str, minutos: int, data: str) -> str:
    registros = carregar()
    registros.append({"assunto": assunto, "minutos": minutos, "data": data})
    salvar(registros)
    return f"Registrado: {minutos} min de {assunto} em {data}."


def resumo_estudos(dias: int) -> str:
    inicio = (date.today() - timedelta(days=dias - 1)).isoformat()
    recentes = [r for r in carregar() if r["data"] >= inicio]
    if not recentes:
        return f"Nenhum estudo registrado nos últimos {dias} dias."

    por_assunto: dict[str, int] = {}
    for r in recentes:
        por_assunto[r["assunto"]] = por_assunto.get(r["assunto"], 0) + r["minutos"]

    linhas = [f"{assunto}: {total} min" for assunto, total in por_assunto.items()]
    total_geral = sum(por_assunto.values())
    return f"Últimos {dias} dias (total {total_geral} min):\n" + "\n".join(linhas)


FUNCOES = {
    "registrar_estudo": registrar_estudo,
    "resumo_estudos": resumo_estudos,
}

FERRAMENTAS = [
    {
        "name": "registrar_estudo",
        "description": "Registra uma sessão de estudo já realizada.",
        "input_schema": {
            "type": "object",
            "properties": {
                "assunto": {"type": "string", "description": "O que foi estudado, ex.: Python, Inglês"},
                "minutos": {"type": "integer", "description": "Duração em minutos"},
                "data": {"type": "string", "description": "Data no formato AAAA-MM-DD"},
            },
            "required": ["assunto", "minutos", "data"],
        },
    },
    {
        "name": "resumo_estudos",
        "description": "Mostra o total de minutos estudados por assunto nos últimos N dias (incluindo hoje).",
        "input_schema": {
            "type": "object",
            "properties": {
                "dias": {"type": "integer", "description": "Quantidade de dias, ex.: 7 para uma semana"},
            },
            "required": ["dias"],
        },
    },
]


# ---------- O agente ----------

def agente_estudos(pedido: str) -> str:
    hoje = date.today()
    sistema = (
        f"Você é um assistente de estudos de um aluno de programação. "
        f"Hoje é {DIAS[hoje.weekday()]}, {hoje.isoformat()}. "
        "Registre o que ele estudou e mostre o progresso usando as ferramentas. "
        "Responda em português, de forma curta e motivadora, sem exagero."
    )
    return rodar_agente(sistema, FERRAMENTAS, FUNCOES, pedido)


if __name__ == "__main__":
    print("Agente de estudos. Digite 'sair' para encerrar.")
    while True:
        pedido = input("\nVocê: ").strip()
        if pedido.lower() == "sair":
            break
        if not pedido:
            continue
        print("Agente:", agente_estudos(pedido))