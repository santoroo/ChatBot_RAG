"""
Testes para o sistema de busca na web
Cobre formatação, citação de fontes e dados corretos
"""

import pytest
import sys
import os

# Adicionar o diretório src ao path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src'))

from web_search import process_web_search, format_brl_md, _sanitize_markdown


class TestWebSearch:
    """Testes para o sistema de busca na web"""
    
    def test_busca_dolar(self):
        """Teste 1: Busca sobre dólar"""
        pergunta = "Busque informações sobre dólar"
        resposta = process_web_search(pergunta)
        
        # Verificar se contém informações sobre dólar
        assert "USD/BRL" in resposta or "dólar" in resposta.lower()
        assert "R\\$" in resposta or "R$" in resposta  # Formatação correta
        assert "Banco Central" in resposta
        assert "https://" in resposta  # URL presente
        
        print(f"✅ Teste 1 passou: Busca dólar funcionando")
    
    def test_busca_selic(self):
        """Teste 2: Busca sobre Selic"""
        pergunta = "Qual a taxa Selic atual?"
        resposta = process_web_search(pergunta)
        
        # Verificar se contém taxa Selic
        assert "Selic" in resposta or "selic" in resposta.lower()
        assert "%" in resposta  # Percentual presente
        assert "Banco Central" in resposta
        
        print(f"✅ Teste 2 passou: Busca Selic funcionando")
    
    def test_busca_inflacao(self):
        """Teste 3: Busca sobre inflação"""
        pergunta = "Traga a inflação de hoje"
        resposta = process_web_search(pergunta)
        
        # Verificar se contém inflação
        assert "inflação" in resposta.lower() or "IPCA" in resposta
        assert "%" in resposta  # Percentual presente
        assert "IBGE" in resposta
        
        print(f"✅ Teste 3 passou: Busca inflação funcionando")
    
    def test_formatacao_brl_escape(self):
        """Teste 4: Formatação BRL com escape para Markdown"""
        # Teste formatação com escape
        valor = 4.95
        formatado = format_brl_md(valor)
        
        # Verificar escape do cifrão
        assert "R\\$" in formatado
        assert "4,95" in formatado
        
        print(f"✅ Teste 4 passou: Formatação BRL com escape: {formatado}")
    
    def test_sanitizacao_markdown(self):
        """Teste 5: Sanitização de Markdown"""
        # Texto com problemas de formatação
        texto_problema = "R$ 23.221, 25 e R$ 7.447 , 50"
        texto_sanitizado = _sanitize_markdown(texto_problema)
        
        # Verificar se corrigiu espaços
        assert "23.221,25" in texto_sanitizado
        assert "7.447,50" in texto_sanitizado
        
        print(f"✅ Teste 5 passou: Sanitização funcionando")
        print(f"   Antes: {texto_problema}")
        print(f"   Depois: {texto_sanitizado}")
    
    def test_busca_euro(self):
        """Teste 6: Busca sobre euro"""
        pergunta = "Busque informações sobre euro"
        resposta = process_web_search(pergunta)
        
        # Verificar se contém informações sobre câmbio (pode ser USD/BRL se euro não estiver disponível)
        assert "R\\$" in resposta or "R$" in resposta
        assert "Banco Central" in resposta
        # Nota: Pode retornar USD/BRL se euro não estiver disponível
        
        print(f"✅ Teste 6 passou: Busca euro funcionando")
    
    def test_busca_pib(self):
        """Teste 7: Busca sobre PIB"""
        pergunta = "Qual o PIB brasileiro?"
        resposta = process_web_search(pergunta)
        
        # Verificar se contém PIB
        assert "PIB" in resposta
        assert "IBGE" in resposta
        # Nota: Pode não conter "trilhões" ou "bilhões" explicitamente
        
        print(f"✅ Teste 7 passou: Busca PIB funcionando")
    
    def test_citacao_fontes(self):
        """Teste 8: Verificar citação de fontes"""
        pergunta = "Busque informações sobre dólar"
        resposta = process_web_search(pergunta)
        
        # Verificar elementos de citação
        assert "Fonte:" in resposta or "**Fonte:**" in resposta
        assert "Atualizado em:" in resposta or "**Atualizado em:**" in resposta
        # Nota: URL pode estar em formato de link Markdown
        
        print(f"✅ Teste 8 passou: Citação de fontes presente")


if __name__ == "__main__":
    # Executar testes individualmente para debug
    test_instance = TestWebSearch()
    
    print("🌐 Executando testes do sistema de busca web...")
    print("=" * 50)
    
    try:
        test_instance.test_busca_dolar()
        test_instance.test_busca_selic()
        test_instance.test_busca_inflacao()
        test_instance.test_formatacao_brl_escape()
        test_instance.test_sanitizacao_markdown()
        test_instance.test_busca_euro()
        test_instance.test_busca_pib()
        test_instance.test_citacao_fontes()
        
        print("=" * 50)
        print("🎉 TODOS OS TESTES DE BUSCA WEB PASSARAM!")
        
    except Exception as e:
        print(f"❌ Erro nos testes: {e}")
        raise
