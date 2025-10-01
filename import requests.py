import requests
import json

url = "http://localhost:11434/api/chat"
modelo = "llama3.1:8b"

print("=== Chatbot Ollama (streaming) ===")
print(f"Usando modelo: {modelo}")
print("Digite sua pergunta ou /exit para sair.\n")

while True:
    pergunta = input("Você: ").strip()
    if pergunta.lower() in ["/exit", "sair", "quit"]:
        print("Encerrando chatbot.")
        break

    payload = {
        "model": modelo,
        "messages": [
            {"role": "system", "content": "Você é um assistente útil e objetivo."},
            {"role": "user", "content": pergunta}
        ],
        "stream": True
    }

    try:
        resposta = requests.post(url, json=payload, stream=True)
        resposta.raise_for_status()

        print("Assistente: ", end="", flush=True)
        for linha in resposta.iter_lines(decode_unicode=True):
            if not linha:
                continue
            try:
                data = json.loads(linha)
            except json.JSONDecodeError:
                continue

            if "message" in data and "content" in data["message"]:
                print(data["message"]["content"], end="", flush=True)

            if data.get("done"):
                break
        print("\n")

    except requests.ConnectionError:
        print("\n[ERRO] Não consegui conectar ao Ollama. Ele está rodando em http://localhost:11434 ?\n")
    except Exception as e:
        print(f"\n[ERRO] {e}\n")
