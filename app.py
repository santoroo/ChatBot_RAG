#!/usr/bin/env python3
"""
Ponto de entrada principal da aplicação
Executa o chatbot Streamlit com RAG de folha de pagamento
"""

import subprocess
import sys
import os

def main():
    """Executa a aplicação principal"""
    print("🚀 Iniciando Chatbot Ollama com RAG de Folha de Pagamento...")
    print("📊 Sistema de evidências ativo")
    print("🔍 RAG configurado para consultas de folha")
    print("=" * 60)
    
    # Verificar se o arquivo principal existe
    if not os.path.exists("chatbot_streamlit.py"):
        print("❌ Erro: Arquivo chatbot_streamlit.py não encontrado")
        sys.exit(1)
    
    # Executar o Streamlit
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", 
            "chatbot_streamlit.py", 
            "--server.port", "8501",
            "--server.headless", "true"
        ], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao executar aplicação: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n👋 Aplicação encerrada pelo usuário")
        sys.exit(0)

if __name__ == "__main__":
    main()
