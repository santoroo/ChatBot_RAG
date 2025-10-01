"""
Testes de integração para o sistema completo
"""
import unittest
import sys
import os

# Adicionar o diretório raiz ao path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rag_payroll import PayrollRAG

class TestIntegration(unittest.TestCase):
    """Testes de integração para o sistema completo"""
    
    def setUp(self):
        """Configuração inicial para os testes"""
        self.rag = PayrollRAG("data/payroll.csv")
    
    def test_case_1_ana_maio_2025(self):
        """Caso de teste 1: Quanto recebi (líquido) em maio/2025? (Ana Souza)"""
        resposta, evidencias = self.rag.query("Quanto recebi (líquido) em maio/2025? (Ana Souza)")
        
        # Verificar resposta esperada
        self.assertIn("R$ 8.418,75", resposta)
        self.assertIn("maio/2025", resposta)
        
        # Verificar evidências
        self.assertEqual(len(evidencias), 1)
        self.assertEqual(evidencias[0]['employee_id'], 'E001')
        self.assertEqual(evidencias[0]['competency'], '2025-05')
        self.assertEqual(evidencias[0]['net_pay'], 8418.75)
    
    def test_case_2_ana_primeiro_trimestre(self):
        """Caso de teste 2: Qual o total líquido de Ana Souza no 1º trimestre de 2025?"""
        resposta, evidencias = self.rag.query("Qual o total líquido de Ana Souza no 1º trimestre de 2025?")
        
        # Verificar resposta esperada (jan+fev+mar = 7725 + 7447.5 + 8048.75 = 23221.25)
        self.assertIn("R$ 23.221,25", resposta)
        # Verificar se contém informações do trimestre
        self.assertTrue("1" in resposta and ("trimestre" in resposta or "trim" in resposta.lower() or "janeiro" in resposta))
        
        # Verificar evidências (3 meses)
        self.assertEqual(len(evidencias), 3)
        competencies = [ev['competency'] for ev in evidencias]
        self.assertIn('2025-01', competencies)
        self.assertIn('2025-02', competencies)
        self.assertIn('2025-03', competencies)
        
        # Verificar total
        total = sum(ev['net_pay'] for ev in evidencias)
        self.assertEqual(total, 23221.25)
    
    def test_case_3_bruno_inss_junho(self):
        """Caso de teste 3: Qual foi o desconto de INSS do Bruno em jun/2025?"""
        resposta, evidencias = self.rag.query("Qual foi o desconto de INSS do Bruno em jun/2025?")
        
        # Verificar resposta esperada
        self.assertIn("R$ 660,00", resposta)
        self.assertIn("junho/2025", resposta)
        
        # Verificar evidências
        self.assertEqual(len(evidencias), 1)
        self.assertEqual(evidencias[0]['employee_id'], 'E002')
        self.assertEqual(evidencias[0]['competency'], '2025-06')
        self.assertEqual(evidencias[0]['deductions_inss'], 660.0)
    
    def test_case_4_bruno_abril_pagamento(self):
        """Caso de teste 4: Quando foi pago o salário de abril/2025 do Bruno e qual o líquido?"""
        resposta, evidencias = self.rag.query("Quando foi pago o salário de abril/2025 do Bruno e qual o líquido?")
        
        # Verificar resposta esperada
        self.assertIn("28/04/2025", resposta)
        self.assertIn("R$ 5.756,25", resposta)
        
        # Verificar evidências
        self.assertEqual(len(evidencias), 1)
        self.assertEqual(evidencias[0]['employee_id'], 'E002')
        self.assertEqual(evidencias[0]['competency'], '2025-04')
        self.assertEqual(evidencias[0]['net_pay'], 5756.25)
        self.assertEqual(evidencias[0]['payment_date'], '2025-04-28')
    
    def test_case_5_bruno_maior_bonus(self):
        """Caso de teste 5: Qual foi o maior bônus do Bruno e em que mês?"""
        resposta, evidencias = self.rag.query("Qual foi o maior bônus do Bruno e em que mês?")
        
        # Verificar resposta esperada
        self.assertIn("R$ 1.200,00", resposta)
        self.assertIn("maio/2025", resposta)
        
        # Verificar evidências
        self.assertEqual(len(evidencias), 1)
        self.assertEqual(evidencias[0]['employee_id'], 'E002')
        self.assertEqual(evidencias[0]['competency'], '2025-05')
        self.assertEqual(evidencias[0]['bonus'], 1200.0)
    
    def test_currency_formatting_consistency(self):
        """Testa consistência na formatação de moeda"""
        test_values = [8418.75, 23221.25, 660.0, 5756.25, 1200.0]
        expected_formats = [
            "R$ 8.418,75",
            "R$ 23.221,25", 
            "R$ 660,00",
            "R$ 5.756,25",
            "R$ 1.200,00"
        ]
        
        for value, expected in zip(test_values, expected_formats):
            formatted = self.rag.format_currency(value)
            self.assertEqual(formatted, expected)
    
    def test_date_parsing_variations(self):
        """Testa diferentes variações de entrada de data"""
        test_cases = [
            ("maio/2025", "2025-05"),
            ("mai/2025", "2025-05"),
            ("maio/25", "2025-05"),
            ("mai/25", "2025-05"),
            ("2025-05", "2025-05"),
            ("5/2025", "2025-05"),
            ("05/2025", "2025-05"),
            ("janeiro/2025", "2025-01"),
            ("jan/2025", "2025-01"),
            ("janeiro/25", "2025-01"),
            ("jan/25", "2025-01"),
        ]
        
        for input_date, expected in test_cases:
            result = self.rag.parse_date_input(input_date)
            self.assertEqual(result, expected, f"Falha para entrada: {input_date}")

if __name__ == '__main__':
    unittest.main()
