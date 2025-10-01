"""
Testes automatizados para o sistema RAG de folha de pagamento
"""
import unittest
import sys
import os
import pandas as pd

# Adicionar o diretório raiz ao path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rag_payroll import PayrollRAG

class TestPayrollRAG(unittest.TestCase):
    """Testes para o sistema RAG de folha de pagamento"""
    
    def setUp(self):
        """Configuração inicial para os testes"""
        self.rag = PayrollRAG("data/payroll.csv")
    
    def test_load_data(self):
        """Testa se os dados são carregados corretamente"""
        self.assertIsNotNone(self.rag.df)
        self.assertEqual(len(self.rag.df), 12)  # 12 registros esperados
        self.assertIn('employee_id', self.rag.df.columns)
        self.assertIn('name', self.rag.df.columns)
        self.assertIn('net_pay', self.rag.df.columns)
    
    def test_parse_date_input(self):
        """Testa parsing de diferentes formatos de data"""
        # Teste formato YYYY-MM
        self.assertEqual(self.rag.parse_date_input("2025-01"), "2025-01")
        self.assertEqual(self.rag.parse_date_input("2025-05"), "2025-05")
        
        # Teste formato mês/ano
        self.assertEqual(self.rag.parse_date_input("maio/2025"), "2025-05")
        self.assertEqual(self.rag.parse_date_input("janeiro/2025"), "2025-01")
        
        # Teste formato abreviado
        self.assertEqual(self.rag.parse_date_input("mai/2025"), "2025-05")
        self.assertEqual(self.rag.parse_date_input("jan/2025"), "2025-01")
        
        # Teste formato com ano de 2 dígitos
        self.assertEqual(self.rag.parse_date_input("maio/25"), "2025-05")
        self.assertEqual(self.rag.parse_date_input("mai/25"), "2025-05")
    
    def test_search_by_employee_id(self):
        """Testa busca por ID do funcionário"""
        # Busca Ana Souza (E001)
        ana_records = self.rag.search_by_employee_id("E001")
        self.assertEqual(len(ana_records), 6)  # 6 registros para Ana
        self.assertTrue(all(ana_records['employee_id'] == 'E001'))
        
        # Busca Bruno Lima (E002)
        bruno_records = self.rag.search_by_employee_id("E002")
        self.assertEqual(len(bruno_records), 6)  # 6 registros para Bruno
        self.assertTrue(all(bruno_records['employee_id'] == 'E002'))
    
    def test_search_by_name(self):
        """Testa busca por nome"""
        # Busca Ana Souza
        ana_records = self.rag.search_by_name("Ana Souza")
        self.assertEqual(len(ana_records), 6)
        self.assertTrue(all(ana_records['name'] == 'Ana Souza'))
        
        # Busca Bruno Lima
        bruno_records = self.rag.search_by_name("Bruno Lima")
        self.assertEqual(len(bruno_records), 6)
        self.assertTrue(all(bruno_records['name'] == 'Bruno Lima'))
    
    def test_search_by_competency(self):
        """Testa busca por competência"""
        # Busca janeiro/2025
        jan_records = self.rag.search_by_competency("janeiro/2025")
        self.assertEqual(len(jan_records), 2)  # Ana e Bruno
        self.assertTrue(all(jan_records['competency'] == '2025-01'))
        
        # Busca maio/2025
        may_records = self.rag.search_by_competency("maio/2025")
        self.assertEqual(len(may_records), 2)  # Ana e Bruno
        self.assertTrue(all(may_records['competency'] == '2025-05'))
    
    def test_format_currency(self):
        """Testa formatação de moeda brasileira"""
        self.assertEqual(self.rag.format_currency(1000.50), "R$ 1.000,50")
        self.assertEqual(self.rag.format_currency(8418.75), "R$ 8.418,75")
        self.assertEqual(self.rag.format_currency(0), "R$ 0,00")
        self.assertEqual(self.rag.format_currency(123456.78), "R$ 123.456,78")
    
    def test_query_net_pay_single_month(self):
        """Testa consulta de salário líquido para um mês específico"""
        # Teste Ana Souza em maio/2025
        resposta, evidencias = self.rag.query("Quanto recebi em maio/2025? (Ana Souza)")
        
        self.assertIn("R$ 8.418,75", resposta)
        self.assertIn("maio/2025", resposta)
        self.assertEqual(len(evidencias), 1)
        self.assertEqual(evidencias[0]['employee_id'], 'E001')
        self.assertEqual(evidencias[0]['competency'], '2025-05')
        self.assertEqual(evidencias[0]['net_pay'], 8418.75)
    
    def test_query_net_pay_quarterly(self):
        """Testa consulta de total líquido do trimestre"""
        # Teste Ana Souza no 1º trimestre
        resposta, evidencias = self.rag.query("Qual o total líquido de Ana Souza no 1º trimestre de 2025?")
        
        self.assertIn("R$ 23.221,25", resposta)  # 7725 + 7447.5 + 8048.75
        # Verificar se contém informações do trimestre
        self.assertTrue("1" in resposta and ("trimestre" in resposta or "trim" in resposta.lower() or "janeiro" in resposta))
        self.assertEqual(len(evidencias), 3)  # 3 meses do trimestre
        
        # Verificar se todos os registros são da Ana no 1º trimestre
        for evidencia in evidencias:
            self.assertEqual(evidencia['employee_id'], 'E001')
            self.assertIn(evidencia['competency'], ['2025-01', '2025-02', '2025-03'])
    
    def test_query_inss(self):
        """Testa consulta de desconto INSS"""
        # Teste Bruno em junho/2025
        resposta, evidencias = self.rag.query("Qual foi o desconto de INSS do Bruno em junho/2025?")
        
        self.assertIn("R$ 660,00", resposta)
        self.assertIn("junho/2025", resposta)
        self.assertEqual(len(evidencias), 1)
        self.assertEqual(evidencias[0]['employee_id'], 'E002')
        self.assertEqual(evidencias[0]['competency'], '2025-06')
        self.assertEqual(evidencias[0]['deductions_inss'], 660.0)
    
    def test_query_payment_date(self):
        """Testa consulta de data de pagamento"""
        # Teste Bruno em abril/2025
        resposta, evidencias = self.rag.query("Quando foi pago o salário de abril/2025 do Bruno e qual o líquido?")
        
        self.assertIn("28/04/2025", resposta)
        self.assertIn("R$ 5.756,25", resposta)
        self.assertEqual(len(evidencias), 1)
        self.assertEqual(evidencias[0]['employee_id'], 'E002')
        self.assertEqual(evidencias[0]['competency'], '2025-04')
    
    def test_query_bonus_maximum(self):
        """Testa consulta de maior bônus"""
        # Teste Bruno - maior bônus
        resposta, evidencias = self.rag.query("Qual foi o maior bônus do Bruno e em que mês?")
        
        self.assertIn("R$ 1.200,00", resposta)
        self.assertIn("maio/2025", resposta)
        self.assertEqual(len(evidencias), 1)
        self.assertEqual(evidencias[0]['employee_id'], 'E002')
        self.assertEqual(evidencias[0]['competency'], '2025-05')
        self.assertEqual(evidencias[0]['bonus'], 1200.0)
    
    def test_query_employee_not_found(self):
        """Testa consulta para funcionário não encontrado"""
        resposta, evidencias = self.rag.query("Quanto recebi em maio/2025? (João Silva)")
        
        self.assertIn("não encontrado", resposta)
        self.assertEqual(len(evidencias), 0)
    
    def test_query_invalid_date(self):
        """Testa consulta com data inválida"""
        resposta, evidencias = self.rag.query("Quanto recebi em dezembro/2025? (Ana Souza)")
        
        self.assertIn("Nenhum registro encontrado", resposta)
        self.assertEqual(len(evidencias), 0)
    
    def test_get_evidence(self):
        """Testa geração de evidências"""
        records = self.rag.search_by_employee_id("E001")
        evidencias = self.rag.get_evidence(records)
        
        self.assertEqual(len(evidencias), 6)
        self.assertIn('employee_id', evidencias[0])
        self.assertIn('name', evidencias[0])
        self.assertIn('competency', evidencias[0])
        self.assertIn('net_pay', evidencias[0])
        self.assertEqual(evidencias[0]['employee_id'], 'E001')
        self.assertEqual(evidencias[0]['name'], 'Ana Souza')

if __name__ == '__main__':
    unittest.main()
