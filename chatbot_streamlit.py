import streamlit as st
import requests
import json
import time
import os
from rag_payroll import PayrollRAG
from web_search import is_web_search_question, process_web_search

# Configuração da página
st.set_page_config(
    page_title="Chatbot Ollama",
    page_icon="🤖",
    layout="wide"
)

# Configurações do Ollama
OLLAMA_URL = "http://localhost:11434/api/chat"
MODELO = "llama3.1:8b"

# Inicializar o estado da sessão
if "messages" not in st.session_state:
    st.session_state.messages = []

# Inicializar RAG
if "payroll_rag" not in st.session_state:
    st.session_state.payroll_rag = PayrollRAG()

# Título da aplicação
st.title("🤖 Chatbot Ollama com RAG")
st.markdown("**Converse com IA e consulte dados de folha de pagamento**")
st.markdown("---")

# Sidebar para configurações
with st.sidebar:
    st.header("⚙️ Configurações")
    modelo_selecionado = st.selectbox(
        "Modelo:",
        ["llama3.1:8b", "llama3.1:70b", "codellama:7b", "mistral:7b"],
        index=0
    )
    
    if st.button("🗑️ Limpar Conversa"):
        st.session_state.messages = []
        st.rerun()
    
    st.markdown("---")
    st.markdown("**Status da Conexão:**")
    
    # Verificar se o Ollama está rodando
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            st.success("✅ Ollama conectado")
        else:
            st.error("❌ Ollama não respondeu")
    except:
        st.error("❌ Ollama não está rodando")
    
    st.markdown("---")
    st.markdown("**📊 RAG de Folha de Pagamento:**")
    st.success("✅ Sistema RAG ativo")
    st.markdown("**Funcionários disponíveis:**")
    st.markdown("• Ana Souza (E001)")
    st.markdown("• Bruno Lima (E002)")
    st.markdown("**Período:** Janeiro a Junho/2025")
    
    st.markdown("---")
    st.markdown("**🔍 Sistema de Evidências:**")
    st.info("""
    **Como funciona:**
    • Cada consulta retorna evidências detalhadas
    • 3 abas organizadas: Resumo, Detalhado, JSON
    • Dados completos dos registros utilizados
    • JSON para análise técnica
    """)
    
    st.markdown("**📋 Exemplos de consultas:**")
    st.markdown("• Total líquido de Ana no 1º trimestre")
    st.markdown("• Salário de Bruno em maio/2025")
    st.markdown("• Desconto INSS de Ana em junho")
    st.markdown("• Maior bônus do Bruno")
    
    st.markdown("---")
    st.markdown("**🌐 Busca na Web:**")
    st.success("✅ Sistema de busca ativo")
    st.markdown("**Exemplos:**")
    st.markdown("• Qual a taxa Selic atual?")
    st.markdown("• Traga a inflação de hoje")
    st.markdown("• Busque informações sobre dólar")
    
    st.markdown("---")
    st.markdown("**💡 Exemplos de perguntas:**")
    st.markdown("• Quanto recebi em maio/2025? (Ana Souza)")
    st.markdown("• Qual o total líquido de Bruno no 1º trimestre?")
    st.markdown("• Qual foi o desconto de INSS do Bruno em junho?")
    st.markdown("• Quando foi pago o salário de abril do Bruno?")

# Função para detectar se a pergunta é sobre folha de pagamento
def is_payroll_question(mensagem):
    """Detecta se a pergunta é sobre folha de pagamento"""
    mensagem_lower = mensagem.lower()
    
    # Excluir palavras que indicam busca web ou perguntas gerais
    web_keywords = [
        'selic', 'taxa', 'inflação', 'dólar', 'atual', 'hoje', 'neymar', 
        'futebol', 'jogador', 'anos', 'idade', 'nascimento', 'quando nasceu',
        'quem é', 'o que é', 'como funciona', 'explicar', 'definir'
    ]
    if any(keyword in mensagem_lower for keyword in web_keywords):
        return False
    
    # Palavras específicas de folha de pagamento
    payroll_keywords = [
        'salário', 'salario', 'líquido', 'liquido', 'folha', 'pagamento',
        'ana souza', 'bruno lima', 'e001', 'e002', 'inss', 'irrf',
        'bônus', 'bonus', 'desconto', 'competência', 'competencia',
        'janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho',
        'jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'trimestre',
        'quanto recebi', 'quando foi pago', 'data de pagamento'
    ]
    
    return any(keyword in mensagem_lower for keyword in payroll_keywords)

# Função para processar pergunta de folha de pagamento
def processar_pergunta_folha(mensagem):
    """Processa pergunta sobre folha de pagamento usando RAG"""
    try:
        resposta, evidencias = st.session_state.payroll_rag.query(mensagem)
        
        # Retornar resposta e evidências separadamente para melhor controle
        return resposta, evidencias
    except Exception as e:
        return f"❌ Erro ao processar consulta de folha: {str(e)}", []

# Função para enviar mensagem para o Ollama
def enviar_mensagem_ollama(mensagem, modelo):
    payload = {
        "model": modelo,
        "messages": [
            {"role": "system", "content": "Você é um assistente útil e objetivo."},
            {"role": "user", "content": mensagem}
        ],
        "stream": True
    }
    
    try:
        response = requests.post(OLLAMA_URL, json=payload, stream=True)
        response.raise_for_status()
        
        resposta_completa = ""
        for linha in response.iter_lines(decode_unicode=True):
            if not linha:
                continue
            try:
                data = json.loads(linha)
            except json.JSONDecodeError:
                continue

            if "message" in data and "content" in data["message"]:
                resposta_completa += data["message"]["content"]

            if data.get("done"):
                break
                
        return resposta_completa
        
    except requests.ConnectionError:
        return "❌ Erro: Não consegui conectar ao Ollama. Verifique se ele está rodando em http://localhost:11434"
    except Exception as e:
        return f"❌ Erro: {e}"

# Container principal do chat
chat_container = st.container()

# Exibir histórico de mensagens
with chat_container:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# Input do usuário
if prompt := st.chat_input("Digite sua mensagem aqui..."):
    # Adicionar mensagem do usuário
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Exibir mensagem do usuário
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Gerar resposta do assistente
    with st.chat_message("assistant"):
        with st.spinner("Pensando..."):
            # Verificar tipo de pergunta
            if is_payroll_question(prompt):
                resposta, evidencias = processar_pergunta_folha(prompt)
                
                # Exibir resposta principal
                st.markdown(resposta)
                
                # Exibir evidências se houver
                if evidencias:
                    st.markdown("---")
                    st.markdown("### 📊 Evidências (Registros Utilizados)")
                    
                    # Criar abas para organizar as evidências
                    tab1, tab2, tab3 = st.tabs(["📋 Resumo", "📄 Detalhado", "🔍 JSON"])
                    
                    with tab1:
                        st.markdown(f"**Total de registros encontrados:** {len(evidencias)}")
                        for i, evidencia in enumerate(evidencias, 1):
                            st.markdown(f"**Registro {i}:** {evidencia['name']} ({evidencia['employee_id']}) - {evidencia['competency']}")
                    
                    with tab2:
                        for i, evidencia in enumerate(evidencias, 1):
                            with st.expander(f"Registro {i}: {evidencia['name']} - {evidencia['competency']}", expanded=False):
                                col1, col2 = st.columns(2)
                                
                                with col1:
                                    st.markdown("**Informações Básicas:**")
                                    st.markdown(f"• **Funcionário:** {evidencia['name']}")
                                    st.markdown(f"• **ID:** {evidencia['employee_id']}")
                                    st.markdown(f"• **Competência:** {evidencia['competency']}")
                                    st.markdown(f"• **Data Pagamento:** {evidencia['payment_date']}")
                                
                                with col2:
                                    st.markdown("**Valores:**")
                                    st.markdown(f"• **Salário Base:** R$ {evidencia['base_salary']:,.2f}")
                                    st.markdown(f"• **Bônus:** R$ {evidencia['bonus']:,.2f}")
                                    st.markdown(f"• **Benefícios VT/VR:** R$ {evidencia['benefits_vt_vr']:,.2f}")
                                    st.markdown(f"• **Outros Vencimentos:** R$ {evidencia['other_earnings']:,.2f}")
                                
                                st.markdown("**Descontos:**")
                                col3, col4 = st.columns(2)
                                with col3:
                                    st.markdown(f"• **INSS:** R$ {evidencia['deductions_inss']:,.2f}")
                                    st.markdown(f"• **IRRF:** R$ {evidencia['deductions_irrf']:,.2f}")
                                with col4:
                                    st.markdown(f"• **Outros:** R$ {evidencia['other_deductions']:,.2f}")
                                
                                st.markdown(f"**💰 Salário Líquido: R$ {evidencia['net_pay']:,.2f}**")
                    
                    with tab3:
                        st.markdown("**JSON Bruto das Evidências:**")
                        st.code(json.dumps(evidencias, indent=2, ensure_ascii=False), language="json")
                        
                        # Botão para copiar JSON
                        if st.button("📋 Copiar JSON", key=f"copy_json_{len(st.session_state.messages)}"):
                            st.code(json.dumps(evidencias, indent=2, ensure_ascii=False), language="json")
                            st.success("JSON copiado! (Use Ctrl+C para copiar)")
                
                # Preparar resposta completa para histórico
                resposta_completa = resposta
                if evidencias:
                    resposta_completa += f"\n\n**Evidências:** {len(evidencias)} registros encontrados"
                    
            elif is_web_search_question(prompt):
                resposta = process_web_search(prompt)
                st.markdown(resposta)
                resposta_completa = resposta
                
            else:
                # Usar Ollama para perguntas gerais
                resposta = enviar_mensagem_ollama(prompt, modelo_selecionado)
                st.markdown(resposta)
                resposta_completa = resposta
    
    # Adicionar resposta à conversa
    st.session_state.messages.append({"role": "assistant", "content": resposta_completa})

# Rodapé
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #666;'>
        <p>💡 Dica: Certifique-se de que o Ollama está rodando localmente</p>
        <p>🔗 <a href='https://ollama.ai' target='_blank'>Ollama.ai</a> | 
        📚 <a href='https://docs.streamlit.io' target='_blank'>Streamlit Docs</a></p>
    </div>
    """, 
    unsafe_allow_html=True
)
