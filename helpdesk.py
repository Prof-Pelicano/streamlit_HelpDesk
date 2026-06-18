import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

def salvar_e_limpar():
    v_data = st.session_state["sel_data"].strftime("%d/%m/%Y")
    v_hora = st.session_state["txt_hora"]
    v_prob = st.session_state["sel_prob"]
    v_obs = st.session_state["txt_obs"]
    v_tec = st.session_state["sel_tec"]

    if v_obs.strip():
        conn = sqlite3.connect(NOME_BANCO)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO tb_chamados (data, hora, problema, obs, tecnico, finalizado) VALUES (?, ?, ?, ?, ?, 0)",
            (v_data, v_hora, v_prob, v_obs, v_tec)
        )
        conn.commit()
        conn.close()

        st.session_state["txt_obs"] = ""
        st.session_state["txt_hora"] = datetime.now().strftime("%H:%M")
        st.session_state["sel_prob"] = LISTA_PROBLEMAS[0]
        st.session_state["sel_tec"] = LISTA_TECNICOS[0]
        
        st.toast("Chamado registrado com sucesso!")
    else:
        st.warning("Por favor, preencha o campo OBS.")



st.set_page_config(layout="wide")
st.title("Gerenciamento de Chamados (1ª Tela)")

NOME_BANCO = "sistema_chamados.db"

conn = sqlite3.connect(NOME_BANCO)
cursor = conn.cursor()
cursor.execute('''
    CREATE TABLE IF NOT EXISTS tb_chamados (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        data TEXT,
        hora TEXT,
        problema TEXT,
        obs TEXT,
        tecnico TEXT,
        finalizado INTEGER DEFAULT 0
    )
''')
conn.close()

LISTA_PROBLEMAS = ["Rede Interna", "Computador não liga", "Impressora", "Instalação de Software"]
LISTA_TECNICOS = ["Luis", "Paulo", "Maria", "Ana"]

with st.container(border=True):
    st.subheader("Registrar / Editar Ocorrência")

    col_data, col_hora, col_prob = st.columns([1.5, 1.5, 3])
    with col_data:
        st.date_input("DATA:", datetime.now(), format="DD/MM/YYYY", key="sel_data")
    with col_hora:
        st.text_input("HORA:", datetime.now().strftime("%H:%M"), key="txt_hora")
    with col_prob:
        st.selectbox("PROBLEMA:", LISTA_PROBLEMAS, key="sel_prob")
        
    col_obs, col_tec = st.columns([4, 3])
    with col_obs:
        st.text_area("OBS:", height=68, key="txt_obs")
    with col_tec:
        st.selectbox("TÉCNICO RESPONSÁVEL:", LISTA_TECNICOS, key="sel_tec")

    st.button("Salvar Registro", type="secondary", on_click=salvar_e_limpar)

st.divider()

st.subheader("Registros no Banco de Dados")

conn = sqlite3.connect(NOME_BANCO)
df_chamados = pd.read_sql_query("SELECT * FROM tb_chamados", conn)
conn.close()

df_chamados["finalizado"] = df_chamados["finalizado"].astype(bool)
df_chamados = df_chamados[["id", "data", "hora", "obs", "problema", "tecnico", "finalizado"]]

dados_editados = st.data_editor(
    df_chamados,
    width="stretch",
    num_rows="dynamic", 
    disabled=["id"],
    column_config={
        "finalizado": st.column_config.CheckboxColumn("Finalizado?", help="Marque se o chamado foi atendido", default=False),
        "problema": st.column_config.SelectboxColumn("Problema", options=LISTA_PROBLEMAS),
        "tecnico": st.column_config.SelectboxColumn("Técnico", options=LISTA_TECNICOS)
    },
    key="grid_chamados"
)

if st.button("Aplicar Modificações (Alterar / Excluir / Finalizar)", type="primary"):
    conn = sqlite3.connect(NOME_BANCO)
    cursor = conn.cursor()
    
    ids_originais = set(df_chamados["id"])
    ids_finais = set(dados_editados["id"].dropna().astype(int))
    ids_deletados = ids_originais - ids_finais
    for id_del in ids_deletados:
        cursor.execute("DELETE FROM tb_chamados WHERE id = ?", (id_del,))
        
    for index, linha in dados_editados.dropna(subset=["id"]).iterrows():
        id_atual = int(linha["id"])
        data_a = linha["data"]
        hora_a = linha["hora"]
        obs_a = linha["obs"]
        prob_a = linha["problema"]
        tec_a = linha["tecnico"]
        fin_a = 1 if linha["finalizado"] else 0
        
        cursor.execute(
            "UPDATE tb_chamados SET data=?, hora=?, obs=?, problema=?, tecnico=?, finalizado=? WHERE id=?",
            (data_a, hora_a, obs_a, prob_a, tec_a, fin_a, id_atual)
        )
        
    conn.commit()
    conn.close()
    st.success("Banco de dados atualizado com sucesso!")
    st.rerun()

    st.divider()

col_espaço, col_botao_dash = st.columns([5, 2])

with col_botao_dash:
    if st.button("📊 IR PARA O DASHBOARD", width="stretch"):
        st.switch_page("pages/dashboard.py")