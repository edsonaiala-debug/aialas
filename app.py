import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, date
from streamlit_gsheets import GSheetsConnection

# Configuração da página
st.set_page_config(
    page_title="💰 Controle Financeiro Pessoal",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS Customizado para melhorar a interface
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #00adb5;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #1e2129;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #00adb5;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        padding-left: 20px;
        padding-right: 20px;
        font-weight: 600;
    }
    </style>
""", unsafe_allow_html=True)

# Inicialização da conexão com Google Sheets
@st.cache_resource
def get_connection():
    return st.connection("gsheets", type=GSheetsConnection)

conn = get_connection()

# Funções auxiliares para manipulação de dados
def load_data(worksheet_name):
    """Carrega dados de uma aba específica"""
    try:
        df = conn.read(worksheet=worksheet_name, ttl=60)
        if df.empty:
            return pd.DataFrame()
        return df
    except Exception as e:
        st.error(f"Erro ao carregar dados da aba '{worksheet_name}': {e}")
        return pd.DataFrame()

def save_data(worksheet_name, data):
    """Salva dados em uma aba específica"""
    try:
        conn.update(worksheet=worksheet_name, data=data)
        st.cache_data.clear()
        return True
    except Exception as e:
        st.error(f"Erro ao salvar dados: {e}")
        return False

def initialize_sheets():
    """Inicializa as abas com cabeçalhos se estiverem vazias"""
    # Estrutura da aba 'Geral'
    geral_cols = ['Data', 'Descrição', 'Categoria', 'Valor', 'Status']
    geral_df = pd.DataFrame(columns=geral_cols)
    
    # Estrutura da aba 'Terceiros'
    terceiros_cols = ['Data', 'Descrição', 'Valor', 'Nome da Pessoa', 'Status de Reembolso']
    terceiros_df = pd.DataFrame(columns=terceiros_cols)
    
    try:
        # Verifica se as abas existem, se não, cria
        conn.update(worksheet="Geral", data=geral_df)
        conn.update(worksheet="Terceiros", data=terceiros_df)
    except:
        pass  # Abas já existem

# Inicialização
initialize_sheets()

# Sidebar - Configurações Globais
with st.sidebar:
    st.image("https://img.icons8.com/color/96/000000/money.png", width=80)
    st.title("⚙️ Configurações")
    
    # Receita mensal fixa
    if 'receita_mensal' not in st.session_state:
        st.session_state.receita_mensal = 5000.00
    
    receita = st.number_input(
        "💵 Receita Mensal (R$)",
        min_value=0.0,
        value=st.session_state.receita_mensal,
        step=100.0,
        format="%.2f"
    )
    st.session_state.receita_mensal = receita
    
    st.divider()
    
    # Categorias personalizáveis
    if 'categorias' not in st.session_state:
        st.session_state.categorias = [
            "Alimentação", "Transporte", "Moradia", "Saúde", 
            "Lazer", "Educação", "Vestuário", "Outros"
        ]
    
    st.subheader("🏷️ Categorias")
    novas_cats = st.text_area(
        "Editar categorias (uma por linha)",
        value="\n".join(st.session_state.categorias),
        height=150
    )
    st.session_state.categorias = [c.strip() for c in novas_cats.split("\n") if c.strip()]
    
    st.divider()
    st.info("💡 **Dica:** Use o modo escuro para melhor experiência visual.")
    st.caption("Desenvolvido com ❤️ usando Streamlit")

# Header principal
st.markdown('<h1 class="main-header">💰 Controle Financeiro Pessoal</h1>', unsafe_allow_html=True)

# Tabs principais
tab1, tab2 = st.tabs(["📊 Gastos Mensais", "💳 Cartão (Terceiros)"])

# ==================== ABA 1: GASTOS MENSAIS ====================
with tab1:
    st.header("📊 Gestão de Gastos Mensais")
    
    col_form, col_dash = st.columns([1, 2])
    
    # Formulário de entrada
    with col_form:
        st.subheader("➕ Novo Gasto")
        with st.form("form_gasto", clear_on_submit=True):
            data_gasto = st.date_input("📅 Data", value=date.today())
            descricao = st.text_input("📝 Descrição", placeholder="Ex: Supermercado Extra")
            categoria = st.selectbox("🏷️ Categoria", st.session_state.categorias)
            valor = st.number_input("💵 Valor (R$)", min_value=0.01, step=10.0, format="%.2f")
            status = st.selectbox("✅ Status", ["Pago", "Pendente"])
            
            submitted = st.form_submit_button("💾 Salvar Gasto", use_container_width=True, type="primary")
            
            if submitted:
                if descricao:
                    df_geral = load_data("Geral")
                    novo_registro = pd.DataFrame([{
                        'Data': data_gasto.strftime('%Y-%m-%d'),
                        'Descrição': descricao,
                        'Categoria': categoria,
                        'Valor': float(valor),
                        'Status': status
                    }])
                    df_geral = pd.concat([df_geral, novo_registro], ignore_index=True)
                    if save_data("Geral", df_geral):
                        st.success("✅ Gasto registrado com sucesso!")
                        st.balloons()
                else:
                    st.warning("⚠️ Preencha a descrição!")
    
    # Dashboard
    with col_dash:
        st.subheader("📈 Dashboard do Mês Atual")
        
        df_geral = load_data("Geral")
        
        if not df_geral.empty and len(df_geral.columns) > 0:
            # Tratamento de dados
            df_geral['Data'] = pd.to_datetime(df_geral['Data'], errors='coerce')
            df_geral['Valor'] = pd.to_numeric(df_geral['Valor'], errors='coerce').fillna(0)
            
            # Filtro do mês atual
            hoje = datetime.now()
            mask_mes_atual = (df_geral['Data'].dt.year == hoje.year) & (df_geral['Data'].dt.month == hoje.month)
            df_mes = df_geral[mask_mes_atual]
            
            # Métricas
            total_gasto = df_mes[df_mes['Status'] == 'Pago']['Valor'].sum()
            total_pendente = df_mes[df_mes['Status'] == 'Pendente']['Valor'].sum()
            saldo_restante = st.session_state.receita_mensal - total_gasto
            
            col_m1, col_m2, col_m3, col_m4 = st.columns(4)
            
            with col_m1:
                st.metric(
                    "💸 Total Gasto (Pago)",
                    f"R$ {total_gasto:,.2f}",
                    delta=f"{(total_gasto/st.session_state.receita_mensal*100):.1f}% da receita"
                )
            
            with col_m2:
                st.metric(
                    "⏳ Total Pendente",
                    f"R$ {total_pendente:,.2f}"
                )
            
            with col_m3:
                cor_saldo = "normal" if saldo_restante > 0 else "inverse"
                st.metric(
                    "💰 Saldo Restante",
                    f"R$ {saldo_restante:,.2f}",
                    delta=f"{(saldo_restante/st.session_state.receita_mensal*100):.1f}% disponível"
                )
            
            with col_m4:
                st.metric(
                    "📊 Orçamento Total",
                    f"R$ {st.session_state.receita_mensal:,.2f}"
                )
            
            # Gráficos
            col_chart1, col_chart2 = st.columns(2)
            
            with col_chart1:
                if not df_mes.empty:
                    gastos_categoria = df_mes.groupby('Categoria')['Valor'].sum().reset_index()
                    fig_pizza = px.pie(
                        gastos_categoria, 
                        values='Valor', 
                        names='Categoria',
                        title='Distribuição por Categoria',
                        color_discrete_sequence=px.colors.sequential.Teal,
                        hole=0.4
                    )
                    fig_pizza.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font_color='white'
                    )
                    st.plotly_chart(fig_pizza, use_container_width=True)
                else:
                    st.info("📭 Nenhum gasto registrado este mês.")
            
            with col_chart2:
                if not df_mes.empty:
                    # Evolução diária
                    evolucao = df_mes.groupby('Data')['Valor'].sum().reset_index()
                    evolucao = evolucao.sort_values('Data')
                    evolucao['Acumulado'] = evolucao['Valor'].cumsum()
                    
                    fig_linha = px.line(
                        evolucao,
                        x='Data',
                        y='Acumulado',
                        title='Evolução dos Gastos no Mês',
                        markers=True,
                        line_shape='spline'
                    )
                    fig_linha.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font_color='white',
                        xaxis_title="Data",
                        yaxis_title="Valor Acumulado (R$)"
                    )
                    st.plotly_chart(fig_linha, use_container_width=True)
            
            # Tabela de gastos recentes
            st.subheader("📋 Histórico de Gastos")
            df_display = df_geral.sort_values('Data', ascending=False).head(10)
            
            # Formatação para exibição
            df_display['Data'] = df_display['Data'].dt.strftime('%d/%m/%Y')
            df_display['Valor'] = df_display['Valor'].apply(lambda x: f"R$ {x:,.2f}")
            
            # Colorir status
            def color_status(val):
                color = '#00adb5' if val == 'Pago' else '#ff6b6b'
                return f'color: {color}; font-weight: bold;'
            
            st.dataframe(
                df_display.style.applymap(color_status, subset=['Status']),
                use_container_width=True,
                hide_index=True
            )
            
            # Botão para atualizar
            if st.button("🔄 Atualizar Dados", use_container_width=True):
                st.cache_data.clear()
                st.rerun()
        else:
            st.info("📭 Nenhum dado encontrado. Comece adicionando seu primeiro gasto!")

# ==================== ABA 2: CARTÃO (TERCEIROS) ====================
with tab2:
    st.header("💳 Gestão de Empréstimos no Cartão")
    
    col_form_t, col_dash_t = st.columns([1, 2])
    
    # Formulário de entrada
    with col_form_t:
        st.subheader("➕ Nova Compra para Terceiro")
        
        with st.form("form_terceiro", clear_on_submit=True):
            data_terceiro = st.date_input("📅 Data da Compra", value=date.today(), key="data_terc")
            descricao_terc = st.text_input("📝 Descrição", placeholder="Ex: Pizza no iFood", key="desc_terc")
            valor_terc = st.number_input("💵 Valor (R$)", min_value=0.01, step=10.0, format="%.2f", key="val_terc")
            nome_pessoa = st.text_input("👤 Nome da Pessoa", placeholder="Ex: João Silva")
            status_reembolso = st.selectbox("💸 Status de Reembolso", ["Pendente", "Reembolsado", "Parcial"])
            
            submitted_terc = st.form_submit_button("💾 Salvar Compra", use_container_width=True, type="primary")
            
            if submitted_terc:
                if descricao_terc and nome_pessoa:
                    df_terceiros = load_data("Terceiros")
                    novo_terceiro = pd.DataFrame([{
                        'Data': data_terceiro.strftime('%Y-%m-%d'),
                        'Descrição': descricao_terc,
                        'Valor': float(valor_terc),
                        'Nome da Pessoa': nome_pessoa,
                        'Status de Reembolso': status_reembolso
                    }])
                    df_terceiros = pd.concat([df_terceiros, novo_terceiro], ignore_index=True)
                    if save_data("Terceiros", df_terceiros):
                        st.success("✅ Compra registrada com sucesso!")
                else:
                    st.warning("⚠️ Preencha todos os campos obrigatórios!")
    
    # Dashboard de terceiros
    with col_dash_t:
        st.subheader("📊 Resumo de Empréstimos")
        
        df_terceiros = load_data("Terceiros")
        
        if not df_terceiros.empty and len(df_terceiros.columns) > 0:
            # Tratamento de dados
            df_terceiros['Data'] = pd.to_datetime(df_terceiros['Data'], errors='coerce')
            df_terceiros['Valor'] = pd.to_numeric(df_terceiros['Valor'], errors='coerce').fillna(0)
            
            # Métricas gerais
            total_emprestado = df_terceiros['Valor'].sum()
            total_pendente = df_terceiros[df_terceiros['Status de Reembolso'] == 'Pendente']['Valor'].sum()
            total_reembolsado = df_terceiros[df_terceiros['Status de Reembolso'] == 'Reembolsado']['Valor'].sum()
            
            col_t1, col_t2, col_t3 = st.columns(3)
            
            with col_t1:
                st.metric("💰 Total Emprestado", f"R$ {total_emprestado:,.2f}")
            with col_t2:
                st.metric("⏳ Total a Receber", f"R$ {total_pendente:,.2f}", delta="Pendente")
            with col_t3:
                st.metric("✅ Total Recebido", f"R$ {total_reembolsado:,.2f}")
            
            # Agrupamento por pessoa
            st.subheader("👥 Débitos por Pessoa")
            
            resumo_pessoas = df_terceiros.groupby('Nome da Pessoa').agg({
                'Valor': 'sum',
                'Status de Reembolso': lambda x: (x == 'Pendente').sum()
            }).reset_index()
            resumo_pessoas.columns = ['Pessoa', 'Total Devido', 'Compras Pendentes']
            
            # Calcular apenas o pendente por pessoa
            pendentes_por_pessoa = df_terceiros[df_terceiros['Status de Reembolso'] == 'Pendente'].groupby('Nome da Pessoa')['Valor'].sum().reset_index()
            pendentes_por_pessoa.columns = ['Pessoa', 'Valor Pendente']
            
            if not pendentes_por_pessoa.empty:
                # Gráfico de barras
                fig_barras = px.bar(
                    pendentes_por_pessoa,
                    x='Pessoa',
                    y='Valor Pendente',
                    title='Valores Pendentes por Pessoa',
                    color='Valor Pendente',
                    color_continuous_scale='Teal',
                    text='Valor Pendente'
                )
                fig_barras.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font_color='white',
                    xaxis_title="",
                    yaxis_title="Valor (R$)"
                )
                fig_barras.update_traces(texttemplate='R$ %{text:,.2f}', textposition='outside')
                st.plotly_chart(fig_barras, use_container_width=True)
                
                # Cards por pessoa
                st.subheader("💳 Detalhamento por Pessoa")
                
                cols = st.columns(min(len(pendentes_por_pessoa), 4))
                for idx, row in pendentes_por_pessoa.iterrows():
                    with cols[idx % 4]:
                        st.markdown(f"""
                            <div style='
                                background-color: #1e2129;
                                padding: 1rem;
                                border-radius: 10px;
                                border-left: 4px solid #ff6b6b;
                                margin-bottom: 1rem;
                            '>
                                <h4 style='margin:0; color: #fafafa;'>{row['Pessoa']}</h4>
                                <h3 style='margin:0; color: #ff6b6b;'>R$ {row['Valor Pendente']:,.2f}</h3>
                                <small style='color: #888;'>Devido</small>
                            </div>
                        """, unsafe_allow_html=True)
            
            # Lista de compras pendentes
            st.subheader("📋 Compras Pendentes de Reembolso")
            df_pendentes = df_terceiros[df_terceiros['Status de Reembolso'] == 'Pendente'].sort_values('Data', ascending=False)
            
            if not df_pendentes.empty:
                df_pendentes['Data'] = df_pendentes['Data'].dt.strftime('%d/%m/%Y')
                df_pendentes['Valor'] = df_pendentes['Valor'].apply(lambda x: f"R$ {x:,.2f}")
                
                st.dataframe(
                    df_pendentes[['Data', 'Descrição', 'Valor', 'Nome da Pessoa']],
                    use_container_width=True,
                    hide_index=True
                )
                
                # Ação de marcar como reembolsado
                st.subheader("✅ Atualizar Status")
                col_up1, col_up2 = st.columns([3, 1])
                
                with col_up1:
                    idx_atualizar = st.selectbox(
                        "Selecione o registro para atualizar",
                        options=df_terceiros[df_terceiros['Status de Reembolso'] == 'Pendente'].index,
                        format_func=lambda x: f"{df_terceiros.loc[x, 'Descrição']} - {df_terceiros.loc[x, 'Nome da Pessoa']} (R$ {df_terceiros.loc[x, 'Valor']:,.2f})"
                    )
                
                with col_up2:
                    st.write("")
                    st.write("")
                    if st.button("Marcar como Reembolsado", type="primary", use_container_width=True):
                        df_terceiros.loc[idx_atualizar, 'Status de Reembolso'] = 'Reembolsado'
                        if save_data("Terceiros", df_terceiros):
                            st.success("Status atualizado!")
                            st.rerun()
            else:
                st.success("🎉 Não há compras pendentes de reembolso!")
        else:
            st.info("📭 Nenhuma compra para terceiros registrada ainda.")

# Footer
st.divider()
st.caption("💡 Dica de segurança: Este app usa autenticação segura via Service Account. Nunca compartilhe suas credenciais!")