"""
Sistema RAG para consultas de folha de pagamento
"""
import pandas as pd
import re
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PayrollRAG:
    def __init__(self, data_path: str = "data/payroll.csv"):
        """Inicializa o sistema RAG com dados de folha de pagamento"""
        self.data_path = data_path
        self.df = None
        self.load_data()
    
    def load_data(self):
        """Carrega os dados de folha de pagamento"""
        try:
            self.df = pd.read_csv(self.data_path)
            logger.info(f"Dados carregados: {len(self.df)} registros")
        except Exception as e:
            logger.error(f"Erro ao carregar dados: {e}")
            raise
    
    def normalize_name(self, name: str) -> str:
        """Normaliza nome para busca (remove acentos, converte para minúsculas)"""
        name = name.lower().strip()
        # Remove acentos básicos
        replacements = {
            'á': 'a', 'à': 'a', 'ã': 'a', 'â': 'a',
            'é': 'e', 'ê': 'e',
            'í': 'i',
            'ó': 'o', 'ô': 'o', 'õ': 'o',
            'ú': 'u', 'ü': 'u',
            'ç': 'c'
        }
        for old, new in replacements.items():
            name = name.replace(old, new)
        return name
    
    def parse_date_input(self, date_input: str) -> Optional[str]:
        """Converte entrada de data para formato YYYY-MM"""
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
            r'(\d{4})-(\d{2})',  # 2025-01
            r'(\d{2})/(\d{4})',  # 01/2025
            r'(\d{1,2})/(\d{4})',  # 1/2025
            r'(\w+)/(\d{4})',    # maio/2025
            r'(\w+)/(\d{2})',    # maio/25
            r'(\d{1,2})/(\d{2})',  # 1/25
        ]
        
        for pattern in patterns:
            match = re.search(pattern, date_input)
            if match:
                if pattern == r'(\d{4})-(\d{2})':
                    return f"{match.group(1)}-{match.group(2)}"
                elif pattern in [r'(\d{2})/(\d{4})', r'(\d{1,2})/(\d{4})']:
                    month = match.group(1).zfill(2)
                    year = match.group(2)
                    if len(year) == 2:
                        year = f"20{year}"
                    return f"{year}-{month}"
                elif pattern == r'(\w+)/(\d{4})':
                    month_name = match.group(1)
                    year = match.group(2)
                    if month_name in months:
                        return f"{year}-{months[month_name]}"
                elif pattern == r'(\w+)/(\d{2})':
                    month_name = match.group(1)
                    year = f"20{match.group(2)}"
                    if month_name in months:
                        return f"{year}-{months[month_name]}"
                elif pattern == r'(\d{1,2})/(\d{2})':
                    month = match.group(1).zfill(2)
                    year = f"20{match.group(2)}"
                    return f"{year}-{month}"
        
        return None
    
    def search_by_name(self, name: str) -> pd.DataFrame:
        """Busca registros por nome"""
        normalized_name = self.normalize_name(name)
        mask = self.df['name'].str.lower().str.normalize('NFD').str.encode('ascii', errors='ignore').str.decode('ascii').str.contains(normalized_name, case=False, na=False)
        return self.df[mask]
    
    def search_by_employee_id(self, employee_id: str) -> pd.DataFrame:
        """Busca registros por ID do funcionário"""
        return self.df[self.df['employee_id'] == employee_id.upper()]
    
    def search_by_competency(self, competency: str) -> pd.DataFrame:
        """Busca registros por competência"""
        parsed_date = self.parse_date_input(competency)
        if parsed_date:
            return self.df[self.df['competency'] == parsed_date]
        return pd.DataFrame()
    
    def search_by_date_range(self, start_date: str, end_date: str) -> pd.DataFrame:
        """Busca registros por intervalo de datas"""
        start_parsed = self.parse_date_input(start_date)
        end_parsed = self.parse_date_input(end_date)
        
        if start_parsed and end_parsed:
            return self.df[(self.df['competency'] >= start_parsed) & (self.df['competency'] <= end_parsed)]
        return pd.DataFrame()
    
    def format_currency(self, value: float) -> str:
        """Formata valor como moeda brasileira"""
        # Formatação correta para moeda brasileira
        formatted = f"{value:,.2f}"
        # Substitui vírgula por ponto temporariamente, depois ponto por vírgula
        formatted = formatted.replace(',', 'TEMP').replace('.', ',').replace('TEMP', '.')
        return f"R$ {formatted}"
    
    def format_date(self, date_str: str) -> str:
        """Formata data para dd/mm/aaaa"""
        try:
            date_obj = datetime.strptime(date_str, '%Y-%m-%d')
            return date_obj.strftime('%d/%m/%Y')
        except:
            return date_str
    
    def get_evidence(self, records: pd.DataFrame) -> List[Dict[str, Any]]:
        """Gera evidências dos registros encontrados"""
        evidence = []
        for _, record in records.iterrows():
            evidence.append({
                'employee_id': record['employee_id'],
                'name': record['name'],
                'competency': record['competency'],
                'net_pay': record['net_pay'],
                'base_salary': record['base_salary'],
                'bonus': record['bonus'],
                'benefits_vt_vr': record['benefits_vt_vr'],
                'other_earnings': record['other_earnings'],
                'deductions_inss': record['deductions_inss'],
                'deductions_irrf': record['deductions_irrf'],
                'other_deductions': record['other_deductions'],
                'payment_date': record['payment_date']
            })
        return evidence
    
    def query(self, question: str) -> Tuple[str, List[Dict[str, Any]]]:
        """Processa pergunta e retorna resposta com evidências"""
        question_lower = question.lower().strip()
        
        # Extrair nome da pergunta
        name_patterns = [
            r'(ana souza|ana)',
            r'(bruno lima|bruno)',
            r'(e001)',
            r'(e002)'
        ]
        
        found_name = None
        for pattern in name_patterns:
            match = re.search(pattern, question_lower)
            if match:
                found_name = match.group(1)
                break
        
        # Se não encontrou nome conhecido, tentar extrair nome entre parênteses
        if not found_name:
            paren_match = re.search(r'\(([^)]+)\)', question_lower)
            if paren_match:
                found_name = paren_match.group(1).strip()
        
        # Extrair período da pergunta
        date_patterns = [
            r'(1.*trimestre|primeiro trimestre)',
            r'(2.*trimestre|segundo trimestre)',
            r'(3.*trimestre|terceiro trimestre)',
            r'(4.*trimestre|quarto trimestre)',
            r'(janeiro|fevereiro|março|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)/?(\d{4})?',
            r'(jan|fev|mar|abr|mai|jun|jul|ago|set|out|nov|dez)/?(\d{4})?',
            r'(\d{4}-\d{2})',
            r'(\d{1,2}/\d{4})',
            r'(\d{1,2}/\d{2})'
        ]
        
        found_date = None
        for pattern in date_patterns:
            match = re.search(pattern, question_lower)
            if match:
                if len(match.groups()) >= 2 and match.group(2):
                    # Padrão com mês e ano
                    found_date = f"{match.group(1)}/{match.group(2)}"
                else:
                    # Padrão simples
                    found_date = match.group(1)
                break
        
        # Processar consulta
        if 'quando foi pago' in question_lower or 'data de pagamento' in question_lower or 'quando foi' in question_lower:
            return self._query_payment_date(found_name, found_date, question_lower)
        elif 'total' in question_lower and 'trimestre' in question_lower:
            return self._query_quarterly_total(found_name, found_date, question_lower)
        elif 'quanto recebi' in question_lower or 'salário líquido' in question_lower or 'líquido' in question_lower:
            return self._query_net_pay(found_name, found_date, question_lower)
        elif 'desconto inss' in question_lower or 'inss' in question_lower:
            return self._query_inss(found_name, found_date, question_lower)
        elif 'desconto irrf' in question_lower or 'irrf' in question_lower:
            return self._query_irrf(found_name, found_date, question_lower)
        elif 'bônus' in question_lower or 'bonus' in question_lower or 'maior' in question_lower:
            return self._query_bonus(found_name, found_date, question_lower)
        else:
            return "Desculpe, não consegui entender sua pergunta. Tente perguntar sobre salário líquido, descontos, bônus ou datas de pagamento.", []
    
    def _query_net_pay(self, name: str, date: str, question: str) -> Tuple[str, List[Dict]]:
        """Consulta salário líquido"""
        if not name:
            return "Por favor, especifique o nome do funcionário (Ana Souza ou Bruno Lima).", []
        
        # Buscar registros
        if name in ['e001', 'ana souza', 'ana']:
            records = self.search_by_employee_id('E001')
        elif name in ['e002', 'bruno lima', 'bruno']:
            records = self.search_by_employee_id('E002')
        else:
            # Tentar buscar por nome primeiro
            records = self.search_by_name(name)
            if records.empty:
                return f"Funcionário '{name}' não encontrado.", []
        
        if records.empty:
            return f"Funcionário '{name}' não encontrado.", []
        
        # Filtrar por data se especificada
        if date:
            parsed_date = self.parse_date_input(date)
            if parsed_date:
                records = records[records['competency'] == parsed_date]
            elif 'trimestre' in date:
                if '1º' in date or 'primeiro' in date:
                    records = records[records['competency'].isin(['2025-01', '2025-02', '2025-03'])]
                elif '2º' in date or 'segundo' in date:
                    records = records[records['competency'].isin(['2025-04', '2025-05', '2025-06'])]
        else:
            # Se não há data especificada, retornar erro
            return "Por favor, especifique o período (mês/ano ou trimestre).", []
        
        if records.empty:
            return f"Nenhum registro encontrado para o período especificado.", []
        
        # Calcular total se múltiplos registros
        if len(records) > 1:
            total = records['net_pay'].sum()
            response = f"Total líquido: {self.format_currency(total)}"
            for _, record in records.iterrows():
                month_name = self._get_month_name(record['competency'])
                response += f"\n• {month_name}: {self.format_currency(record['net_pay'])}"
        else:
            record = records.iloc[0]
            month_name = self._get_month_name(record['competency'])
            response = f"Salário líquido em {month_name}: {self.format_currency(record['net_pay'])}"
        
        evidence = self.get_evidence(records)
        return response, evidence
    
    def _query_inss(self, name: str, date: str, question: str) -> Tuple[str, List[Dict]]:
        """Consulta desconto INSS"""
        if not name:
            return "Por favor, especifique o nome do funcionário (Ana Souza ou Bruno Lima).", []
        
        # Buscar registros
        if name in ['e001', 'ana souza', 'ana']:
            records = self.search_by_employee_id('E001')
        elif name in ['e002', 'bruno lima', 'bruno']:
            records = self.search_by_employee_id('E002')
        else:
            records = self.search_by_name(name)
        
        if records.empty:
            return f"Funcionário '{name}' não encontrado.", []
        
        # Filtrar por data se especificada
        if date:
            parsed_date = self.parse_date_input(date)
            if parsed_date:
                records = records[records['competency'] == parsed_date]
        else:
            # Se não há data especificada, retornar erro
            return "Por favor, especifique o período (mês/ano).", []
        
        if records.empty:
            return f"Nenhum registro encontrado para o período especificado.", []
        
        record = records.iloc[0]
        month_name = self._get_month_name(record['competency'])
        response = f"Desconto INSS em {month_name}: {self.format_currency(record['deductions_inss'])}"
        
        evidence = self.get_evidence(records)
        return response, evidence
    
    def _query_irrf(self, name: str, date: str, question: str) -> Tuple[str, List[Dict]]:
        """Consulta desconto IRRF"""
        if not name:
            return "Por favor, especifique o nome do funcionário (Ana Souza ou Bruno Lima).", []
        
        # Buscar registros
        if name in ['e001', 'ana souza', 'ana']:
            records = self.search_by_employee_id('E001')
        elif name in ['e002', 'bruno lima', 'bruno']:
            records = self.search_by_employee_id('E002')
        else:
            records = self.search_by_name(name)
        
        if records.empty:
            return f"Funcionário '{name}' não encontrado.", []
        
        # Filtrar por data se especificada
        if date:
            parsed_date = self.parse_date_input(date)
            if parsed_date:
                records = records[records['competency'] == parsed_date]
        else:
            # Se não há data especificada, retornar erro
            return "Por favor, especifique o período (mês/ano).", []
        
        if records.empty:
            return f"Nenhum registro encontrado para o período especificado.", []
        
        record = records.iloc[0]
        month_name = self._get_month_name(record['competency'])
        response = f"Desconto IRRF em {month_name}: {self.format_currency(record['deductions_irrf'])}"
        
        evidence = self.get_evidence(records)
        return response, evidence
    
    def _query_bonus(self, name: str, date: str, question: str) -> Tuple[str, List[Dict]]:
        """Consulta bônus"""
        if not name:
            return "Por favor, especifique o nome do funcionário (Ana Souza ou Bruno Lima).", []
        
        # Buscar registros
        if name in ['e001', 'ana souza', 'ana']:
            records = self.search_by_employee_id('E001')
        elif name in ['e002', 'bruno lima', 'bruno']:
            records = self.search_by_employee_id('E002')
        else:
            records = self.search_by_name(name)
        
        if records.empty:
            return f"Funcionário '{name}' não encontrado.", []
        
        # Filtrar por data se especificada
        if date:
            parsed_date = self.parse_date_input(date)
            if parsed_date:
                records = records[records['competency'] == parsed_date]
        else:
            # Se não há data especificada, retornar erro
            return "Por favor, especifique o período (mês/ano).", []
        
        if records.empty:
            return f"Nenhum registro encontrado para o período especificado.", []
        
        if 'maior' in question or 'máximo' in question:
            max_bonus = records['bonus'].max()
            max_record = records[records['bonus'] == max_bonus].iloc[0]
            month_name = self._get_month_name(max_record['competency'])
            response = f"Maior bônus: {self.format_currency(max_bonus)} em {month_name}"
            evidence = self.get_evidence(records[records['bonus'] == max_bonus])
        else:
            record = records.iloc[0]
            month_name = self._get_month_name(record['competency'])
            response = f"Bônus em {month_name}: {self.format_currency(record['bonus'])}"
            evidence = self.get_evidence(records)
        
        return response, evidence
    
    def _query_payment_date(self, name: str, date: str, question: str) -> Tuple[str, List[Dict]]:
        """Consulta data de pagamento"""
        if not name:
            return "Por favor, especifique o nome do funcionário (Ana Souza ou Bruno Lima).", []
        
        # Buscar registros
        if name in ['e001', 'ana souza', 'ana']:
            records = self.search_by_employee_id('E001')
        elif name in ['e002', 'bruno lima', 'bruno']:
            records = self.search_by_employee_id('E002')
        else:
            records = self.search_by_name(name)
        
        if records.empty:
            return f"Funcionário '{name}' não encontrado.", []
        
        # Filtrar por data se especificada
        if date:
            parsed_date = self.parse_date_input(date)
            if parsed_date:
                records = records[records['competency'] == parsed_date]
        else:
            # Se não há data especificada, retornar erro
            return "Por favor, especifique o período (mês/ano).", []
        
        if records.empty:
            return f"Nenhum registro encontrado para o período especificado.", []
        
        record = records.iloc[0]
        month_name = self._get_month_name(record['competency'])
        payment_date = self.format_date(record['payment_date'])
        response = f"Pagamento de {month_name}: {payment_date} - Valor líquido: {self.format_currency(record['net_pay'])}"
        
        evidence = self.get_evidence(records)
        return response, evidence
    
    def _query_quarterly_total(self, name: str, date: str, question: str) -> Tuple[str, List[Dict]]:
        """Consulta total do trimestre"""
        if not name:
            return "Por favor, especifique o nome do funcionário (Ana Souza ou Bruno Lima).", []
        
        # Buscar registros
        if name in ['e001', 'ana souza', 'ana']:
            records = self.search_by_employee_id('E001')
        elif name in ['e002', 'bruno lima', 'bruno']:
            records = self.search_by_employee_id('E002')
        else:
            records = self.search_by_name(name)
        
        if records.empty:
            return f"Funcionário '{name}' não encontrado.", []
        
        # Filtrar por trimestre
        if date and ('1' in date or 'primeiro' in date):
            records = records[records['competency'].isin(['2025-01', '2025-02', '2025-03'])]
            quarter_name = "1º trimestre de 2025"
        elif date and ('2' in date or 'segundo' in date):
            records = records[records['competency'].isin(['2025-04', '2025-05', '2025-06'])]
            quarter_name = "2º trimestre de 2025"
        else:
            return "Por favor, especifique o trimestre (1º ou 2º).", []
        
        if records.empty:
            return f"Nenhum registro encontrado para o {quarter_name}.", []
        
        total = records['net_pay'].sum()
        response = f"Total líquido do {quarter_name}: {self.format_currency(total)}"
        
        for _, record in records.iterrows():
            month_name = self._get_month_name(record['competency'])
            response += f"\n• {month_name}: {self.format_currency(record['net_pay'])}"
        
        evidence = self.get_evidence(records)
        return response, evidence
    
    def _get_month_name(self, competency: str) -> str:
        """Converte competência para nome do mês"""
        month_map = {
            '2025-01': 'janeiro/2025',
            '2025-02': 'fevereiro/2025',
            '2025-03': 'marco/2025',  # Sem acento para evitar problemas de codificação
            '2025-04': 'abril/2025',
            '2025-05': 'maio/2025',
            '2025-06': 'junho/2025'
        }
        return month_map.get(competency, competency)
