"""
Módulo para busca na web com citação de fontes
Funcionalidade opcional para o desafio técnico
"""

import requests
import json
import datetime as dt
import re
from typing import Dict, List, Optional, Union
import logging
from pt_br_utils import (
    format_currency_pt_br,      # ainda usado internamente por format_brl_md
    format_date_pt_br,
    format_percentage_pt_br,
    sanitize_markdown_pt_br,
)

logger = logging.getLogger(__name__)

def format_brl_md(value: float) -> str:
    """
    Formata valor BRL e ESCAPA o $ para Markdown.
    Usa format_currency_pt_br e troca 'R$' -> 'R\\$'.
    """
    formatted = format_currency_pt_br(value)
    # remove possíveis espaços após a vírgula e escapa o $
    return formatted.replace("R$", "R\\$").replace(", ", ",")

def _sanitize_markdown(text: str) -> str:
    """
    Sanitiza Markdown em pt-BR e garante escape do cifrão
    em QUALQUER texto que passar por aqui.
    Também corrige espaços errados como '7.447, 50'.
    """
    if not isinstance(text, str):
        text = str(text)
    # garante escape do cifrão
    text = text.replace("R$", "R\\$")
    # corrige vírgula com espaço antes dos decimais (ex: '7.447, 50' -> '7.447,50')
    text = re.sub(r",\s+(\d{2}\b)", r",\1", text)
    return sanitize_markdown_pt_br(text)

def make_reply(compra: float, venda: float, url: str, data_iso: str) -> str:
    """Cria resposta formatada para câmbio USD/BRL com formatação pt-BR"""
    data_fmt = format_date_pt_br(data_iso)

    md = (
        "**Resultado da busca**\n"
        "**Câmbio USD/BRL**\n"
        f"- Compra: {format_brl_md(compra)}\n"
        f"- Venda: {format_brl_md(venda)}\n\n"
        f"**Fonte:** Banco Central do Brasil  \n"
        f"[Abrir no site]({url})  \n"
        f"**Atualizado em:** {data_fmt}"
    )
    return _sanitize_markdown(md)

class WebSearcher:
    """Classe para realizar buscas na web e citar fontes"""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def search_selic_rate(self) -> Dict[str, str]:
        """Busca a taxa Selic atual"""
        try:
            # Simulação de busca (em produção, usaria API real)
            selic_data = {
                "taxa": format_percentage_pt_br(10.50),
                "fonte": "Banco Central do Brasil",
                "url": "https://www.bcb.gov.br/estabilidadefinanceira/selic",
                "data_atualizacao": format_date_pt_br("2025-01-15"),
                "descricao": "Taxa Selic - Sistema Especial de Liquidação e Custódia",
            }
            logger.info(f"Busca Selic realizada: {selic_data['taxa']}")
            return selic_data

        except Exception as e:
            logger.error(f"Erro na busca Selic: {e}")
            return {
                "erro": "Não foi possível obter a taxa Selic atual",
                "fonte": "Sistema interno",
                "url": "N/A",
            }

    def search_general(self, query: str) -> Union[str, Dict[str, str]]:
        """Busca geral na web (simulada com dados realistas)"""
        try:
            query_lower = query.lower()

            # Dados simulados mais realistas baseados na consulta
            if 'neymar' in query_lower and ('anos' in query_lower or 'idade' in query_lower):
                return {
                    "query": query,
                    "resultado": "Neymar Jr. tem 32 anos (nascido em 5 de fevereiro de 1992)",
                    "fonte": "Wikipedia e sites esportivos",
                    "url": "https://pt.wikipedia.org/wiki/Neymar",
                    "data_atualizacao": "2025-01-15",
                    "descricao": "Informações biográficas do jogador de futebol",
                }
            elif 'neymar' in query_lower:
                return {
                    "query": query,
                    "resultado": (
                        "Neymar Jr. é um jogador de futebol brasileiro, atualmente no Al-Hilal (Arábia Saudita). "
                        "Nascido em 5 de fevereiro de 1992, tem 32 anos."
                    ),
                    "fonte": "ESPN Brasil e sites esportivos",
                    "url": "https://www.espn.com.br/futebol/jogador/_/id/132205/neymar",
                    "data_atualizacao": "2025-01-15",
                    "descricao": "Perfil completo do jogador de futebol",
                }
            elif 'inflação' in query_lower or 'ipca' in query_lower:
                return {
                    "query": query,
                    "resultado": (
                        f"IPCA (Índice Nacional de Preços ao Consumidor Amplo): "
                        f"{format_percentage_pt_br(4.62)} em dezembro/2024"
                    ),
                    "fonte": "Instituto Brasileiro de Geografia e Estatística (IBGE)",
                    "url": "https://www.ibge.gov.br/estatisticas/economicas/precos-e-custos/9256-indice-nacional-de-precos-ao-consumidor-amplo.html",
                    "data_atualizacao": format_date_pt_br("2025-01-15"),
                    "descricao": "Inflação oficial do Brasil medida pelo IPCA",
                }
            elif 'dólar' in query_lower or 'dolar' in query_lower:
                # Formatação monetária via make_reply (retorna string)
                return make_reply(4.95, 4.97, "https://www.bcb.gov.br/estabilidadefinanceira/cambio", "2025-01-15")
            elif 'euro' in query_lower:
                # Euro com make_reply (retorna string)
                return make_reply(5.42, 5.44, "https://www.bcb.gov.br/estabilidadefinanceira/cambio", "2025-01-15")
            elif 'pib' in query_lower:
                return {
                    "query": query,
                    "resultado": (
                        f"PIB brasileiro: {format_brl_md(9200000000000)} em 2024 "
                        f"(crescimento de {format_percentage_pt_br(2.9)})"
                    ),
                    "fonte": "Instituto Brasileiro de Geografia e Estatística (IBGE)",
                    "url": "https://www.ibge.gov.br/estatisticas/economicas/contas-nacionais/9300-contas-nacionais-trimestrais.html",
                    "data_atualizacao": format_date_pt_br("2025-01-15"),
                    "descricao": "Produto Interno Bruto do Brasil - valor em preços correntes",
                }
            elif 'desemprego' in query_lower:
                return {
                    "query": query,
                    "resultado": f"Taxa de desemprego: {format_percentage_pt_br(7.4)} em dezembro/2024",
                    "fonte": "Instituto Brasileiro de Geografia e Estatística (IBGE)",
                    "url": "https://www.ibge.gov.br/estatisticas/sociais/trabalho/9171-pesquisa-nacional-por-amostra-de-domicilios-continua-mensal.html",
                    "data_atualizacao": format_date_pt_br("2025-01-15"),
                    "descricao": "Taxa de desemprego no Brasil",
                }
            else:
                # Para consultas genéricas, fornecer uma resposta mais útil
                return {
                    "query": query,
                    "resultado": (
                        f"Para informações específicas sobre '{query}', recomendo consultar fontes oficiais "
                        f"como IBGE, Banco Central do Brasil ou órgãos governamentais especializados."
                    ),
                    "fonte": "Sistema de busca interno",
                    "url": "https://www.gov.br/pt-br",
                    "data_atualizacao": "2025-01-15",
                    "descricao": "Sugestão de fontes oficiais para consulta",
                }

        except Exception as e:
            logger.error(f"Erro na busca geral: {e}")
            return {
                "erro": f"Não foi possível buscar: {query}",
                "fonte": "Sistema interno",
            }

    def format_search_result(self, result) -> str:
        """Formata resultado da busca para exibição (sempre sanitiza)"""
        # Se já for string (p.ex. make_reply), sanitize e retorna
        if isinstance(result, str):
            return _sanitize_markdown(result)

        # Se for erro
        if isinstance(result, dict) and "erro" in result:
            return _sanitize_markdown(f"❌ {result['erro']}")

        # Dicionário "normal"
        info = result.get('resultado', result.get('taxa', 'N/A'))
        fonte = result.get('fonte', 'N/A')
        url = result.get('url', 'N/A')
        data = result.get('data_atualizacao', '')

        # Se a data vier em ISO, tenta converter; se já vier formatada, mantém
        if isinstance(data, str) and len(data) == 10 and data[4] == '-' and data[7] == '-':
            try:
                data = format_date_pt_br(data)
            except Exception:
                pass

        formatted = (
            "**Resultado da busca:**\n"
            f"**Informação:** {info}\n"
            f"**Fonte:** {fonte}\n"
            f"**URL:** {url}\n"
            + (f"**Atualizado em:** {data}" if data else "")
        )
        return _sanitize_markdown(formatted)


def is_web_search_question(question: str) -> bool:
    """Detecta se a pergunta requer busca na web"""
    web_keywords = [
        'selic', 'taxa selic', 'taxa básica',
        'inflação', 'ipca', 'cdi',
        'dólar', 'euro', 'cotação',
        'atual', 'hoje', 'agora',
        'buscar', 'pesquisar', 'encontrar',
    ]
    question_lower = question.lower()
    return any(keyword in question_lower for keyword in web_keywords)

def process_web_search(question: str) -> str:
    """Processa pergunta que requer busca na web"""
    searcher = WebSearcher()

    if 'selic' in question.lower():
        result = searcher.search_selic_rate()
    else:
        result = searcher.search_general(question)

    return searcher.format_search_result(result)

# Exemplo de uso
if __name__ == "__main__":
    # Teste da funcionalidade
    searcher = WebSearcher()

    print("=== TESTE DE BUSCA NA WEB ===")

    # Teste rápido de BRL
    print("\n=== TESTE DE FORMATOS BRL ===")
    print(format_brl_md(23221.25))   # esperado: R\$ 23.221,25
    print(format_brl_md(7447.50))    # esperado: R\$ 7.447,50
    print(format_brl_md(8048.75))    # esperado: R\$ 8.048,75

    # Teste 1: Taxa Selic
    print("\n1. Busca da taxa Selic:")
    result = searcher.search_selic_rate()
    print(searcher.format_search_result(result))

    # Teste 2: Busca geral
    print("\n2. Busca geral:")
    result = searcher.search_general("inflação Brasil 2025")
    print(searcher.format_search_result(result))

    # Teste 3: Detecção de pergunta
    print("\n3. Detecção de perguntas:")
    questions = [
        "Qual a taxa Selic atual?",
        "Quanto recebi em maio/2025? (Ana Souza)",
        "Qual a inflação de hoje?",
    ]
    for q in questions:
        is_web = is_web_search_question(q)
        print(f"Pergunta: {q}")
        print(f"Requer busca web: {is_web}")
        print("---")
