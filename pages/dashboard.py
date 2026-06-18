import streamlit as st
import sqlite3
import pandas as pd
import altair as alt

st.set_page_config(layout="wide")
st.title("Painel Indicador - Dashboard (2ª Tela)")

NOME_BANCO = "sistema_chamados.db"

conn = sqlite3.connect(NOME_BANCO)
df_dados = pd.read_sql_query("SELECT * FROM tb_chamados", conn)
conn.close()

if df_dados.empty:
    st.warning("Ainda não existem chamados registrados no banco de dados para gerar os gráficos.")

    if st.button("⬅️ Voltar para Gerenciamento de Chamados"):
        st.switch_page("app.py")
else:
    df_dados["finalizado"] = df_dados["finalizado"].astype(bool)

    col_f1, col_f2, col_f3 = st.columns(3)
    
    with col_f1:
        lista_tecnicos = ["Todos"] + list(df_dados["tecnico"].unique())
        filtro_tec = st.selectbox("Filtrar por TÉCNICO:", lista_tecnicos)
        
    with col_f2:
        lista_problemas = ["Todos"] + list(df_dados["problema"].unique())
        filtro_prob = st.selectbox("Filtrar por PROBLEMA:", lista_problemas)

    with col_f3:
        lista_atrasados = ["Todos", "Finalizados", "Pendentes"] 
        filtro_atrasados = st.selectbox("Filtrar por STATUS:", lista_atrasados)    

    df_filtrado = df_dados.copy()
    if filtro_tec != "Todos":
        df_filtrado = df_filtrado[df_filtrado["tecnico"] == filtro_tec]
    if filtro_prob != "Todos":
        df_filtrado = df_filtrado[df_filtrado["problema"] == filtro_prob]
    if filtro_atrasados != "Todos":
        df_filtrado = df_filtrado[df_filtrado["finalizado"] == (filtro_atrasados == "Finalizados")] 

    total_finalizados = int(df_filtrado[df_filtrado["finalizado"] == True].shape[0])
    total_atrasados = int(df_filtrado[df_filtrado["finalizado"] == False].shape[0])

    col_m1, col_m2 = st.columns(2)
    with col_m1:
        st.metric(label="FINALIZADOS (Atendidos)", value=total_finalizados)
    with col_m2:
        st.metric(label="EM ATRASO / PENDENTES", 
                  value=total_atrasados, 
                  delta=f"{total_atrasados} pendentes",
                  delta_color="inverse")

    st.divider()

    st.markdown("### Listagem de Ocorrências Filtradas")
    
    df_exibição = df_filtrado[["id", "data", "hora", "obs", "problema", "tecnico", "finalizado"]].copy()
    df_exibição.columns = ["ID", "Data", "Hora", "Observação", "Problema", "Técnico", "Atendido"]
    
    st.dataframe(df_exibição, width="stretch")

    st.divider()

    st.markdown("### Análise Visual Demandada")
    col_g1, col_g2 = st.columns(2)

    with col_g1:
        st.write("#### Distribuição de Chamados por Status")
        
        df_status = df_filtrado["finalizado"].map({True: "Finalizado",
                                                    False: "Pendente"}).value_counts().reset_index()
        df_status.columns = ["Status", "Quantidade"]
        
        grafico_pizza = alt.Chart(df_status).mark_arc(innerRadius=0).encode(
            theta=alt.Theta(field="Quantidade", type="quantitative"),
            color=alt.Color(field="Status", type="nominal",
                             scale=alt.Scale(domain=["Finalizado", "Pendente"], 
                                             range=["#2ca02c", "#d62728"]))
        ).properties(height=300)
        
        st.altair_chart(grafico_pizza, width="stretch")

    with col_g2:
        st.write("#### Volume de Ocorrências por Tipo de Problema")
        
        df_prob_chart = df_filtrado["Problema" if "Problema" in df_filtrado.columns else "problema"].value_counts().reset_index()
        df_prob_chart.columns = ["Problema", "Quantidade"]
        
        grafico_barras = alt.Chart(df_prob_chart).mark_bar(color="#1f77b4").encode(
            x=alt.X("Problema", axis=alt.Axis(labelAngle=0), title="Tipo de Incidente"),
            y=alt.Y("Quantidade", title="Total Registrado")
        ).properties(height=300)
        
        st.altair_chart(grafico_barras, width="stretch")

    st.divider()
    col_espaco, col_btn_voltar = st.columns([5, 2])
    with col_btn_voltar:
        if st.button("VOLTAR PARA TELA DE CADASTRO", width="stretch"):
            st.switch_page("app.py")