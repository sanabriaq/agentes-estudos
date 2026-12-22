import anthropic
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic()
MODELO = "claude-haiku-4-5-20251001"


def rodar_agente(sistema, ferramentas, funcoes, pedido, max_passos=6):
    """Laço genérico: serve para qualquer agente."""
    mensagens = [{"role": "user", "content": pedido}]

    for _ in range(max_passos):
        resposta = client.messages.create(
            model=MODELO,
            max_tokens=1024,
            system=sistema,
            tools=ferramentas,
            messages=mensagens,
        )

        if resposta.stop_reason != "tool_use":
            return "".join(b.text for b in resposta.content if b.type == "text")

        mensagens.append({"role": "assistant", "content": resposta.content})
        resultados = []
        for bloco in resposta.content:
            if bloco.type == "tool_use":
                print(f"  [ferramenta] {bloco.name} {bloco.input}")
                try:
                    resultado = funcoes[bloco.name](**bloco.input)
                    erro = False
                except Exception as e:
                    resultado = f"Erro ao executar a ferramenta: {e}"
                    erro = True
                resultados.append({
                    "type": "tool_result",
                    "tool_use_id": bloco.id,
                    "content": resultado,
                    "is_error": erro,
                })
        mensagens.append({"role": "user", "content": resultados})

    return "Parei: passos demais para um único pedido."