"""
Utilitários para formatação pt-BR
Regras do projeto: moedas (R$) e datas (dd/mm/aaaa)
"""

import re
import datetime as dt
from datetime import datetime
from typing import Union, Optional

def format_currency_pt_br(value: float) -> str:
    """
    Formata valor como moeda brasileira: R$ 1.234,56
    Regra: R$ + ponto para milhares + vírgula para decimais
    """
    return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def parse_date_variations(date_input: str) -> Optional[str]:
    """
    Aceita variações de data e converte para formato pt-BR (dd/mm/aaaa)
    
    Variações aceitas:
    - "maio/25" -> "01/05/2025"
    - "2025-05" -> "01/05/2025" 
    - "mai/2025" -> "01/05/2025"
    - "15/05/2025" -> "15/05/2025"
    - "2025-05-15" -> "15/05/2025"
    """
    if not date_input:
        return None
    
    date_input = date_input.lower().strip()
    
    # Mapeamento de meses
    months = {
        'janeiro': '01', 'jan': '01', 'jan/': '01',
        'fevereiro': '02', 'fev': '02', 'fev/': '02',
        'março': '03', 'mar': '03', 'mar/': '03',
        'abril': '04', 'abr': '04', 'abr/': '04',
        'maio': '05', 'mai': '05', 'mai/': '05',
        'junho': '06', 'jun': '06', 'jun/': '06',
        'julho': '07', 'jul': '07', 'jul/': '07',
        'agosto': '08', 'ago': '08', 'ago/': '08',
        'setembro': '09', 'set': '09', 'set/': '09',
        'outubro': '10', 'out': '10', 'out/': '10',
        'novembro': '11', 'nov': '11', 'nov/': '11',
        'dezembro': '12', 'dez': '12', 'dez/': '12'
    }
    
    # Padrões de data
    patterns = [
        # dd/mm/aaaa (já em formato pt-BR)
        (r'^(\d{1,2})/(\d{1,2})/(\d{4})$', lambda m: f"{m.group(1).zfill(2)}/{m.group(2).zfill(2)}/{m.group(3)}"),
        
        # aaaa-mm-dd -> dd/mm/aaaa
        (r'^(\d{4})-(\d{1,2})-(\d{1,2})$', lambda m: f"{m.group(3).zfill(2)}/{m.group(2).zfill(2)}/{m.group(1)}"),
        
        # aaaa-mm -> 01/mm/aaaa
        (r'^(\d{4})-(\d{1,2})$', lambda m: f"01/{m.group(2).zfill(2)}/{m.group(1)}"),
        
        # mês/aa -> 01/mm/20aa
        (r'^(\w+)/(\d{2})$', lambda m: f"01/{months.get(m.group(1), '01')}/20{m.group(2)}"),
        
        # mês/aaaa -> 01/mm/aaaa
        (r'^(\w+)/(\d{4})$', lambda m: f"01/{months.get(m.group(1), '01')}/{m.group(2)}"),
    ]
    
    for pattern, formatter in patterns:
        match = re.match(pattern, date_input)
        if match:
            try:
                return formatter(match)
            except:
                continue
    
    return None

def format_date_pt_br(date_input: Union[str, dt.date]) -> str:
    """
    Formata data para padrão pt-BR (dd/mm/aaaa)
    Aceita string ou objeto datetime
    """
    if isinstance(date_input, dt.date):
        return date_input.strftime("%d/%m/%Y")
    
    if isinstance(date_input, str):
        # Tentar converter variações para pt-BR
        parsed = parse_date_variations(date_input)
        if parsed:
            return parsed
        
        # Tentar converter ISO para pt-BR
        try:
            if '-' in date_input:
                date_obj = dt.datetime.strptime(date_input, '%Y-%m-%d').date()
                return date_obj.strftime("%d/%m/%Y")
        except:
            pass
    
    return str(date_input)

def sanitize_markdown_pt_br(text: str) -> str:
    """
    Sanitiza texto Markdown para formatação pt-BR
    Remove espaços extras e corrige formatação
    """
    # Remover espaços antes de pontuação
    text = re.sub(r'\s+([,:;])', r'\1', text)
    
    # Corrigir espaços em decimais (23.221, 25 -> 23.221,25)
    text = re.sub(r',\s+(\d{2}\b)', r',\1', text)
    
    # Remover múltiplos espaços
    text = re.sub(r'[ ]{2,}', ' ', text)
    
    return text.strip()

def format_percentage_pt_br(value: float) -> str:
    """
    Formata percentual para padrão pt-BR: 10,50%
    """
    return f"{value:.2f}".replace('.', ',') + '%'

# Exemplo de uso
if __name__ == "__main__":
    # Teste de formatação de moeda
    print("=== TESTE FORMATACAO PT-BR ===")
    print(f"Moeda: {format_currency_pt_br(1234.56)}")
    print(f"Moeda: {format_currency_pt_br(4.95)}")
    
    # Teste de formatação de data
    print(f"\nData 'maio/25': {parse_date_variations('maio/25')}")
    print(f"Data '2025-05': {parse_date_variations('2025-05')}")
    print(f"Data 'mai/2025': {parse_date_variations('mai/2025')}")
    print(f"Data '15/05/2025': {parse_date_variations('15/05/2025')}")
    
    # Teste de percentual
    print(f"\nPercentual: {format_percentage_pt_br(10.5)}")
