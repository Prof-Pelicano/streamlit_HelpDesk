import streamlit as st
import pandas as pd

st.title("Dashboard de Vendas Simplificado")

dados = {
    "Produto": ["Teclado Mecânico", 
                "Mouse Wireless", 
                "Monitor Ultrawide", 
                "Cadeira Ergonômica"],
    "Quantidade Vendida": [45, 80, 15, 23],
    "Faturamento (R$)": [11250, 14400, 21750, 25300]
}

filtro = [10, 20, 30, 40, 50]

df = pd.DataFrame(dados)

st.sidebar.header("Filtros do Sistema")
produto_selecionado = st.sidebar.selectbox("Escolha um produto para inspecionar:",df["Produto"])
selecao_filtro = st.sidebar.selectbox("Threshold Venda:",filtro)

dados_filtrados = df[df["Produto"] == produto_selecionado]

df_Filtro = df[df["Quantidade Vendida"] > selecao_filtro] 

st.write(f"### Detalhes de: {produto_selecionado}")
col1, col2 = st.columns(2)
col1.metric("Qtd Vendida", int(dados_filtrados["Quantidade Vendida"].iloc[0]))
col2.metric("Faturamento", f"R$ {dados_filtrados['Faturamento (R$)'].iloc[0]:,}")

st.write("### Tabela Geral de Produtos")
st.dataframe(df_Filtro, use_container_width=True)

st.write("### Gráfico de Faturamento por Produto")
st.bar_chart(data=df, x="Produto", y="Faturamento (R$)")