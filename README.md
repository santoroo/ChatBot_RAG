# 🤖 Chatbot Ollama com RAG de Folha de Pagamento

Uma interface web moderna para interagir com modelos de IA do Ollama e consultar dados de folha de pagamento usando RAG (Retrieval-Augmented Generation).

## 🚀 Funcionalidades

### Chat Geral
- ✅ Interface web intuitiva e responsiva
- ✅ Suporte a múltiplos modelos do Ollama
- ✅ Histórico de conversas persistente
- ✅ Streaming de respostas em tempo real
- ✅ Verificação de status da conexão
- ✅ Botão para limpar conversa
- ✅ Design moderno e limpo

### RAG de Folha de Pagamento
- ✅ Consultas inteligentes sobre salários e descontos
- ✅ Suporte a múltiplos formatos de data (maio/2025, 2025-05, mai/25)
- ✅ Formatação automática de moeda brasileira (R$ 8.418,75)
- ✅ Cálculos de totais por trimestre
- ✅ Busca por funcionário (Ana Souza, Bruno Lima)
- ✅ Evidências claras com citação de fontes
- ✅ Tratamento robusto de erros

### Busca na Web
- ✅ Integração com sistema de busca web
- ✅ Citação de fontes confiáveis
- ✅ Suporte a consultas sobre taxa Selic, inflação, cotações
- ✅ Detecção automática de perguntas que requerem busca web

## 📋 Pré-requisitos

1. **Python 3.10+** instalado
2. **Ollama** instalado e rodando localmente
3. Pelo menos um modelo baixado no Ollama (ex: `llama3.1:8b`)

## 🛠️ Instalação

1. **Clone o repositório:**
   ```bash
   git clone <url-do-repositorio>
   cd CAPDESAFIO
   ```

2. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure as variáveis de ambiente:**
   ```bash
   cp env.example .env
   # Edite o arquivo .env se necessário
   ```

4. **Certifique-se de que o Ollama está rodando:**
   ```bash
   ollama serve
   ```

5. **Baixe um modelo (se ainda não tiver):**
   ```bash
   ollama pull llama3.1:8b
   ```

## 🎯 Como usar

### Executar a aplicação

**Opção 1 - Comando direto:**
```bash
python -m streamlit run chatbot_streamlit.py
```

**Opção 2 - Ponto de entrada principal:**
```bash
python -m app
```

2. **Abra seu navegador** em `http://localhost:8501`

### Exemplos de consultas de folha de pagamento

- **"Quanto recebi em maio/2025? (Ana Souza)"**
- **"Qual o total líquido de Bruno no 1º trimestre de 2025?"**
- **"Qual foi o desconto de INSS do Bruno em junho/2025?"**
- **"Quando foi pago o salário de abril/2025 do Bruno e qual o líquido?"**
- **"Qual foi o maior bônus do Bruno e em que mês?"**

### Exemplos de consultas de busca web

- **"Qual a taxa Selic atual?"**
- **"Traga a inflação de hoje"**
- **"Busque informações sobre dólar"**
- **"Qual a cotação do euro?"**

### Formatos de data aceitos

- `maio/2025`, `mai/2025`, `maio/25`, `mai/25`
- `2025-05`, `5/2025`, `05/2025`
- `janeiro/2025`, `jan/2025`, `janeiro/25`, `jan/25`
- `1º trimestre`, `primeiro trimestre`, `2º trimestre`, `segundo trimestre`

## 🧪 Testes

Execute os testes automatizados:

```bash
# Executar todos os testes
python -m pytest tests/

# Executar testes específicos
python -m pytest tests/test_payroll_rag.py
python -m pytest tests/test_integration.py

# Executar com verbose
python -m pytest tests/ -v
```

### Casos de teste implementados

- ✅ Consulta de salário líquido por mês
- ✅ Cálculo de total por trimestre
- ✅ Consulta de descontos (INSS, IRRF)
- ✅ Busca de maior bônus
- ✅ Consulta de data de pagamento
- ✅ Formatação de moeda brasileira
- ✅ Parsing de diferentes formatos de data
- ✅ Tratamento de funcionário não encontrado
- ✅ Validação de evidências

## 📊 Dataset

O sistema utiliza dados de folha de pagamento sintéticos com:

- **2 funcionários:** Ana Souza (E001) e Bruno Lima (E002)
- **6 meses de dados:** Janeiro a Junho de 2025
- **Campos:** salário base, bônus, benefícios, descontos, líquido, data de pagamento

## 🔧 Modelos Suportados

- `llama3.1:8b` (padrão)
- `llama3.1:70b`
- `codellama:7b`
- `mistral:7b`

## 🐛 Solução de Problemas

**Erro de conexão:**
- Verifique se o Ollama está rodando: `ollama serve`
- Confirme se a porta 11434 está livre
- Teste a conexão: `curl http://localhost:11434/api/tags`

**Modelo não encontrado:**
- Baixe o modelo: `ollama pull nome_do_modelo`
- Verifique se o modelo está disponível: `ollama list`

**Erro no RAG:**
- Verifique se o arquivo `data/payroll.csv` existe
- Confirme se o pandas está instalado: `pip install pandas`

## 📁 Estrutura dos Arquivos

```
├── app.py                 # Ponto de entrada principal (python -m app)
├── chatbot_streamlit.py   # Aplicação principal Streamlit
├── rag_payroll.py         # Sistema RAG para folha de pagamento
├── web_search.py          # Sistema de busca na web
├── data/
│   └── payroll.csv        # Dataset de folha de pagamento
├── tests/
│   ├── test_payroll_rag.py    # Testes unitários do RAG
│   └── test_integration.py    # Testes de integração
├── requirements.txt        # Dependências Python
├── env.example            # Exemplo de variáveis de ambiente
├── pytest.ini            # Configuração dos testes
├── README.md              # Este arquivo
├── CHECKLIST_DESAFIO.md   # Checklist completo do desafio
├── EVIDENCE_EXAMPLES.md   # Exemplos de evidências
└── import requests.py     # Código original (console)
```

## 🎨 Personalização

Você pode personalizar:
- **Modelos:** Adicione novos modelos na lista do selectbox
- **Sistema prompt:** Modifique a mensagem do sistema no código
- **Interface:** Altere cores, ícones e layout no código Streamlit
- **RAG:** Adicione novos campos ou funcionários no dataset
- **Formatação:** Modifique a formatação de moeda e datas

## 🚀 Funcionalidades Avançadas

### RAG Inteligente
- Detecção automática de perguntas sobre folha de pagamento
- Parsing robusto de datas em múltiplos formatos
- Formatação automática de moeda brasileira
- Geração de evidências com citação de fontes

### Tratamento de Erros
- Validação de funcionários existentes
- Tratamento de datas inválidas
- Mensagens de erro claras e úteis
- Logs estruturados para debugging

## 📝 Licença

Este projeto é de código aberto e pode ser usado livremente.

---

**Desenvolvido com ❤️ usando Streamlit, Ollama e RAG**
