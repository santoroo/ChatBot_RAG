#!/usr/bin/env python3
"""
Script principal para executar o chatbot
Desafio Técnico - Chatbot RAG
"""

import sys
import os
import subprocess

if __name__ == "__main__":
    # Executar o Streamlit diretamente
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", 
            "src/chatbot_streamlit.py",
            "--server.port", "8502"
        ], check=True)
    except subprocess.CalledProcessError as e:
        print(f"Erro ao executar Streamlit: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nAplicação interrompida pelo usuário.")
        sys.exit(0)
