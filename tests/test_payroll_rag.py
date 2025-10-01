"""
Testes para o sistema RAG de folha de pagamento
Cobre consultas simples, agregados e formatação BRL
"""

import pytest
import sys
import os

# Adicionar o diretório src ao path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src'))

from rag_payroll import PayrollRAG
from pt_br_utils import format_currency_pt_br, format_date_pt_br, parse_date_variations


class TestPayrollRAG:
    """Testes para o sistema RAG de folha de pagamento"""
    
    @pytest.fixture
    def rag_system(self):
        """Fixture para inicializar o sistema RAG"""
        return PayrollRAG()
    
    def test_consulta_simples_liquido_mes(self, rag_system):
        """Teste 1: Consulta simples - líquido por mês (Ana Souza, maio/2025)"""
        pergunta = "Quanto recebi em maio/2025? (Ana Souza)"
        resposta, evidencias = rag_system.query(pergunta)
        
        # Verificar se encontrou o registro
        assert len(evidencias) == 1
        assert evidencias[0]['employee_id'] == 'E001'
        assert evidencias[0]['competency'] == '2025-05'
        assert evidencias[0]['net_pay'] == 8418.75
        
        # Verificar formatação BRL
        assert "R$ 8.418,75" in resposta or "R$ 8.418,75" in resposta.replace("R\\$", "R$")
        
        print(f"✅ Teste 1 passou: {resposta}")
    
    def test_consulta_agregado_trimestre(self, rag_system):
        """Teste 2: Consulta agregada - total do 1º trimestre (Ana Souza)"""
        pergunta = "Qual o total líquido de Ana Souza no 1º trimestre de 2025?"
        resposta, evidencias = rag_system.query(pergunta)
        
        # Verificar se encontrou 3 registros (jan, fev, mar)
        assert len(evidencias) == 3
        
        # Verificar se os registros são do 1º trimestre
        competencies = [ev['competency'] for ev in evidencias]
        assert '2025-01' in competencies
        assert '2025-02' in competencies
        assert '2025-03' in competencies
        
        # Verificar total (7725.0 + 7447.5 + 8048.75 = 23221.25)
        total_esperado = 7725.0 + 7447.5 + 8048.75
        total_calculado = sum(ev['net_pay'] for ev in evidencias)
        assert abs(total_calculado - total_esperado) < 0.01
        
        # Verificar formatação BRL do total
        assert "R$ 23.221,25" in resposta or "R$ 23.221,25" in resposta.replace("R\\$", "R$")
        
        print(f"✅ Teste 2 passou: {resposta}")
    
    def test_consulta_desconto_inss(self, rag_system):
        """Teste 3: Consulta desconto INSS (Bruno, junho/2025)"""
        pergunta = "Qual foi o desconto de INSS do Bruno em jun/2025?"
        resposta, evidencias = rag_system.query(pergunta)
        
        # Verificar se encontrou o registro
        assert len(evidencias) == 1
        assert evidencias[0]['employee_id'] == 'E002'
        assert evidencias[0]['competency'] == '2025-06'
        assert evidencias[0]['deductions_inss'] == 660.0
        
        # Verificar formatação BRL
        assert "R$ 660,00" in resposta or "R$ 660,00" in resposta.replace("R\\$", "R$")
        
        print(f"✅ Teste 3 passou: {resposta}")
    
    def test_consulta_data_pagamento(self, rag_system):
        """Teste 4: Consulta data de pagamento e líquido (Bruno, abril/2025)"""
        pergunta = "Quando foi pago o salário de abril/2025 do Bruno e qual o líquido?"
        resposta, evidencias = rag_system.query(pergunta)
        
        # Verificar se encontrou o registro
        assert len(evidencias) == 1
        assert evidencias[0]['employee_id'] == 'E002'
        assert evidencias[0]['competency'] == '2025-04'
        assert evidencias[0]['net_pay'] == 5756.25
        assert evidencias[0]['payment_date'] == '2025-04-28'
        
        # Verificar se contém data e valor
        assert "28/04/2025" in resposta or "2025-04-28" in resposta
        assert "R$ 5.756,25" in resposta or "R$ 5.756,25" in resposta.replace("R\\$", "R$")
        
        print(f"✅ Teste 4 passou: {resposta}")
    
    def test_consulta_maior_bonus(self, rag_system):
        """Teste 5: Consulta maior bônus (Bruno)"""
        pergunta = "Qual foi o maior bônus do Bruno e em que mês?"
        resposta, evidencias = rag_system.query(pergunta)
        
        # Verificar se encontrou o registro com maior bônus
        assert len(evidencias) == 1
        assert evidencias[0]['employee_id'] == 'E002'
        assert evidencias[0]['competency'] == '2025-05'
        assert evidencias[0]['bonus'] == 1200.0
        
        # Verificar formatação BRL
        assert "R$ 1.200,00" in resposta or "R$ 1.200,00" in resposta.replace("R\\$", "R$")
        assert "maio" in resposta.lower() or "2025-05" in resposta
        
        print(f"✅ Teste 5 passou: {resposta}")
    
    def test_formatacao_brl(self):
        """Teste 6: Formatação de moeda brasileira"""
        # Teste valores simples
        assert format_currency_pt_br(1234.56) == "R$ 1.234,56"
        assert format_currency_pt_br(8418.75) == "R$ 8.418,75"
        assert format_currency_pt_br(23221.25) == "R$ 23.221,25"
        
        # Teste valores com zeros
        assert format_currency_pt_br(660.0) == "R$ 660,00"
        assert format_currency_pt_br(1200.0) == "R$ 1.200,00"
        
        print("✅ Teste 6 passou: Formatação BRL correta")
    
    def test_parsing_datas(self):
        """Teste 7: Parsing de variações de data"""
        # Teste variações aceitas
        assert parse_date_variations("maio/25") == "01/05/2025"
        assert parse_date_variations("2025-05") == "01/05/2025"
        assert parse_date_variations("mai/2025") == "01/05/2025"
        assert parse_date_variations("15/05/2025") == "15/05/2025"
        assert parse_date_variations("2025-05-15") == "15/05/2025"
        
        print("✅ Teste 7 passou: Parsing de datas funcionando")
    
    def test_consulta_funcionario_inexistente(self, rag_system):
        """Teste 8: Consulta funcionário inexistente"""
        pergunta = "Quanto recebi em maio/2025? (João Silva)"
        resposta, evidencias = rag_system.query(pergunta)
        
        # Verificar mensagem de erro
        assert "não encontrado" in resposta.lower()
        assert len(evidencias) == 0
        
        print(f"✅ Teste 8 passou: {resposta}")
    
    def test_consulta_periodo_inexistente(self, rag_system):
        """Teste 9: Consulta período inexistente"""
        pergunta = "Quanto recebi em dezembro/2025? (Ana Souza)"
        resposta, evidencias = rag_system.query(pergunta)
        
        # Verificar mensagem de erro
        assert "não encontrado" in resposta.lower() or "nenhum registro" in resposta.lower()
        assert len(evidencias) == 0
        
        print(f"✅ Teste 9 passou: {resposta}")
    
    def test_consulta_numero_funcionarios(self, rag_system):
        """Teste 10: Consulta número de funcionários"""
        pergunta = "Quantos funcionários temos?"
        resposta, evidencias = rag_system.query(pergunta)
        
        # Verificar se encontrou 2 funcionários
        assert "2" in resposta
        assert "Ana Souza" in resposta
        assert "Bruno Lima" in resposta
        assert len(evidencias) == 1
        
        print(f"✅ Teste 10 passou: {resposta}")
    
    def test_consulta_media_pagamentos(self, rag_system):
        """Teste 11: Consulta média de pagamentos"""
        pergunta = "Qual a média de pagamentos?"
        resposta, evidencias = rag_system.query(pergunta)
        
        # Verificar se contém média e detalhes
        assert "R$" in resposta
        assert "média" in resposta.lower()
        assert "menor" in resposta.lower()
        assert "maior" in resposta.lower()
        assert len(evidencias) == 1
        
        print(f"✅ Teste 11 passou: {resposta}")
    
    def test_consulta_total_pagamentos(self, rag_system):
        """Teste 12: Consulta total pago no período"""
        pergunta = "Total pago no período"
        resposta, evidencias = rag_system.query(pergunta)
        
        # Verificar se contém total e detalhes
        assert "R$" in resposta
        assert "total" in resposta.lower()
        assert "funcionários" in resposta.lower()
        assert len(evidencias) == 1
        
        print(f"✅ Teste 12 passou: {resposta}")
    
    def test_consulta_estatisticas_gerais(self, rag_system):
        """Teste 13: Consulta estatísticas gerais"""
        pergunta = "Estatísticas gerais"
        resposta, evidencias = rag_system.query(pergunta)
        
        # Verificar se contém todas as estatísticas
        assert "funcionários" in resposta.lower()
        assert "total pago" in resposta.lower()
        assert "média" in resposta.lower()
        assert "menor" in resposta.lower()
        assert "maior" in resposta.lower()
        assert len(evidencias) == 1
        
        print(f"✅ Teste 13 passou: {resposta}")


if __name__ == "__main__":
    # Executar testes individualmente para debug
    test_instance = TestPayrollRAG()
    rag = PayrollRAG()
    
    print("🧪 Executando testes do sistema RAG...")
    print("=" * 50)
    
    try:
        test_instance.test_consulta_simples_liquido_mes(rag)
        test_instance.test_consulta_agregado_trimestre(rag)
        test_instance.test_consulta_desconto_inss(rag)
        test_instance.test_consulta_data_pagamento(rag)
        test_instance.test_consulta_maior_bonus(rag)
        test_instance.test_formatacao_brl()
        test_instance.test_parsing_datas()
        test_instance.test_consulta_funcionario_inexistente(rag)
        test_instance.test_consulta_periodo_inexistente(rag)
        
        print("=" * 50)
        print("🎉 TODOS OS TESTES PASSARAM!")
        
    except Exception as e:
        print(f"❌ Erro nos testes: {e}")
        raise
