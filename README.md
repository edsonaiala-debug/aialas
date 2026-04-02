# 💰 Controle Financeiro Pessoal

Aplicativo web para gerenciamento financeiro pessoal com integração ao Google Sheets em tempo real.

## 🚀 Funcionalidades

- **Gastos Mensais**: Registro e acompanhamento de despesas pessoais
- **Dashboard Interativo**: Visualização de gastos por categoria e evolução temporal
- **Controle de Terceiros**: Gestão de compras no cartão para amigos/familiares
- **Sincronização em Tempo Real**: Dados salvos instantaneamente no Google Sheets
- **Modo Escuro**: Interface moderna e fácil de usar

## 📋 Pré-requisitos

1. Conta Google
2. Projeto no Google Cloud Platform
3. Python 3.9+

## 🔧 Configuração do Google Cloud

1. Acesse [Google Cloud Console](https://console.cloud.google.com/)
2. Crie um novo projeto
3. Ative as APIs:
   - Google Sheets API
   - Google Drive API
4. Crie uma Service Account:
   - IAM & Admin &gt; Service Accounts &gt; Create
   - Gere uma chave JSON
   - Anote o email da service account
5. Compartilhe sua planilha com o email da service account (permissão: Editor)

## 🛠️ Instalação Local

```bash
# Clone o repositório
git clone https://github.com/seu-usuario/meu-controle-financeiro.git
cd meu-controle-financeiro

# Crie ambiente virtual
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Instale dependências
pip install -r requirements.txt

# Configure as secrets
# Edite .streamlit/secrets.toml com suas credenciais

# Execute
streamlit run app.py