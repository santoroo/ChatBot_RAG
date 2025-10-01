# Sistema de Evidências - Exemplos

O sistema RAG de folha de pagamento retorna evidências detalhadas para cada consulta, mostrando exatamente quais registros foram utilizados para gerar a resposta.

## Estrutura das Evidências

Cada evidência contém os seguintes campos:

```json
{
  "employee_id": "E001",
  "name": "Ana Souza", 
  "competency": "2025-01",
  "net_pay": 7725.0,
  "base_salary": 8000,
  "bonus": 500,
  "benefits_vt_vr": 600,
  "other_earnings": 0,
  "deductions_inss": 880.0,
  "deductions_irrf": 495.0,
  "other_deductions": 0,
  "payment_date": "2025-01-28"
}
```

## Exemplos de Consultas e Evidências

### 1. Consulta de Salário Líquido (Mês Específico)

**Pergunta:** "Quanto recebi em maio/2025? (Ana Souza)"

**Resposta:** Salário líquido em maio/2025: R$ 8.418,75

**Evidências:** 1 registro
- Registro de maio/2025 da Ana Souza (E001)

### 2. Consulta de Total do Trimestre

**Pergunta:** "Quanto pedir o total líquido de Ana Souza no 1º trimestre de 2025?"

**Resposta:** Total líquido do 1º trimestre de 2025: R$ 23.221,25

**Evidências:** 3 registros
- Janeiro/2025: R$ 7.725,00
- Fevereiro/2025: R$ 7.447,50  
- Março/2025: R$ 8.048,75

### 3. Consulta de Desconto INSS

**Pergunta:** "Qual o desconto INSS do Bruno em junho/2025?"

**Resposta:** Desconto INSS em junho/2025: R$ 660,00

**Evidências:** 1 registro
- Registro de junho/2025 do Bruno Lima (E002)

### 4. Consulta de Bônus

**Pergunta:** "Qual foi o maior bônus do Bruno?"

**Resposta:** Maior bônus: R$ 1.200,00 em maio/2025

**Evidências:** 1 registro
- Registro de maio/2025 do Bruno Lima (E002)

## Como as Evidências São Exibidas

No Streamlit, as evidências são exibidas em duas formas:

1. **Formato Legível:** Lista detalhada com todos os campos de cada registro
2. **Formato JSON:** JSON bruto para análise técnica

### Exemplo de Exibição no Streamlit

```
**Evidências (Registros Utilizados):**

**Registro 1:**
• **Funcionário:** Ana Souza (E001)
• **Competência:** 2025-01
• **Salário Base:** 8000
• **Bônus:** 500
• **Benefícios VT/VR:** 600
• **Outros Vencimentos:** 0
• **Desconto INSS:** 880.0
• **Desconto IRRF:** 495.0
• **Outros Descontos:** 0
• **Salário Líquido:** 7725.0
• **Data de Pagamento:** 2025-01-28

**JSON das Evidências:**
```json
[
  {
    "employee_id": "E001",
    "name": "Ana Souza",
    "competency": "2025-01",
    "net_pay": 7725.0,
    "base_salary": 8000,
    "bonus": 500,
    "benefits_vt_vr": 600,
    "other_earnings": 0,
    "deductions_inss": 880.0,
    "deductions_irrf": 495.0,
    "other_deductions": 0,
    "payment_date": "2025-01-28"
  }
]
```

## Benefícios do Sistema de Evidências

1. **Transparência:** Mostra exatamente quais dados foram usados
2. **Auditoria:** Permite verificar a origem das informações
3. **Debugging:** Facilita identificar problemas nas consultas
4. **Confiabilidade:** Usuário pode validar os resultados
5. **Análise Técnica:** JSON permite integração com outras ferramentas

## Implementação Técnica

- **Método `get_evidence()`:** Gera evidências a partir de registros pandas
- **Retorno da consulta:** Tupla (resposta, evidências)
- **Formatação:** Evidências são formatadas para exibição legível
- **JSON:** Evidências também são retornadas em formato JSON bruto
