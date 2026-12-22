from nucleo import rodar_agente
from agente_agenda import agente_agenda
from agente_estudos import agente_estudos

# Para o coordenador, cada agente é uma "ferramenta"
FUNCOES = {
    "falar_com_agente_agenda": agente_agenda,
    "falar_com_agente_estudos": agente_estudos,
}

FERRAMENTAS = [
    {
        "name": "falar_com_agente_agenda",
        "description": (
            "Repassa um pedido ao agente de agenda, que consulta e marca "
            "compromissos (consultas, reuniões e eventos com data e hora)."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "pedido": {
                    "type": "string",
                    "description": "O pedido completo, com todos os detalhes (o quê e quando).",
                },
            },
            "required": ["pedido"],
        },
    },
    {
        "name": "falar_com_agente_estudos",
        "description": (
            "Repassa um pedido ao agente de estudos, que registra o que a "
            "pessoa estudou e mostra o progresso dos estudos."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "pedido": {
                    "type": "string",
                    "description": "O pedido completo, com todos os detalhes (assunto, duração, data).",
                },
            },
            "required": ["pedido"],
        },
    },
]

SISTEMA = (
    "Você é um coordenador. Você NÃO marca compromissos nem registra estudos "
    "por conta própria: entenda o pedido e repasse ao agente certo usando as "
    "ferramentas. Se o pedido envolver os dois assuntos, chame os dois agentes. "
    "Se não for de nenhum dos dois, diga educadamente que não consegue ajudar. "
    "Depois, responda em português, de forma curta, resumindo o que foi feito."
)


def coordenador(pedido: str) -> str:
    return rodar_agente(SISTEMA, FERRAMENTAS, FUNCOES, pedido)


if __name__ == "__main__":
    print("Coordenador (agenda + estudos). Digite 'sair' para encerrar.")
    while True:
        pedido = input("\nVocê: ").strip()
        if pedido.lower() == "sair":
            break
        if not pedido:
            continue
        print("Coordenador:", coordenador(pedido))