from nucleo import client, MODELO
from agente_agenda import FERRAMENTAS, FUNCOES

mensagens = [{"role": "user", "content": "Marque uma reunião de equipe no dia 2026-12-30 às 9h, e se não der, marque às 10h"}]

# 1ª chamada: a IA pede a ferramenta
resposta = client.messages.create(
    model=MODELO, max_tokens=1024, tools=FERRAMENTAS, messages=mensagens
)
print("1º stop_reason:", resposta.stop_reason)

for b in resposta.content:
    if b.type == "text":
        print("IA disse:", b.text)

# Seu código executa a função
bloco = next(b for b in resposta.content if b.type == "tool_use")
resultado = FUNCOES[bloco.name](**bloco.input)
print("Resultado da função:", resultado)

# Devolve à IA: o pedido dela + o resultado (mesmo id)
mensagens.append({"role": "assistant", "content": resposta.content})
mensagens.append({
    "role": "user",
    "content": [{"type": "tool_result", "tool_use_id": bloco.id, "content": resultado}],
})

# 2ª chamada: agora a IA conhece o resultado
final = client.messages.create(
    model=MODELO, max_tokens=1024, tools=FERRAMENTAS, messages=mensagens
)
print("2º stop_reason:", final.stop_reason)
print("Resposta final:", final.content[0].text)