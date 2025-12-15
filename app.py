import streamlit as st
import pandas as pd
from datetime import date
import plotly.express as px
from io import BytesIO

# ======================================================
# CONFIGURAÇÃO DA PÁGINA
# ======================================================
st.set_page_config(page_title="Análise de Cenários – Confinamento", layout="wide")

# ======================================================
# LOGIN SIMPLES (SEM SECRETS)
# ======================================================
USUARIO_CORRETO = "Vinicius"
SENHA_CORRETA = "Analiseteste"

if "logado" not in st.session_state:
    st.session_state.logado = False

if not st.session_state.logado:
    st.title("🔐 Acesso Restrito")
    usuario = st.text_input("Usuário")
    senha = st.text_input("Senha", type="password")

    if st.button("Entrar"):
        if usuario == USUARIO_CORRETO and senha == SENHA_CORRETA:
            st.session_state.logado = True
            st.rerun()
        else:
            st.error("Usuário ou senha incorretos")
    st.stop()

# ======================================================
# TÍTULO
# ======================================================
st.title("📊 Análise Comparativa – 3 Cenários de Confinamento")

# ======================================================
# FUNÇÃO DE CÁLCULO
# ======================================================
def calcular_resultados(d):
    dias = (d["data_final"] - d["data_inicial"]).days
    ganho_peso = d["peso_final"] - d["peso_inicial"]
    gmd = ganho_peso / dias if dias > 0 else 0

    peso_ini_arroba = d["peso_inicial"] / 30
    peso_fin_arroba = d["peso_carcaca"] / 15
    producao_arroba = peso_fin_arroba - peso_ini_arroba

    consumo_total_ms = d["consumo_ms"] * dias
    peso_medio = (d["peso_inicial"] + d["peso_final"]) / 2
    consumo_pc = (d["consumo_ms"] / peso_medio) * 100 if peso_medio > 0 else 0

    custo_alimentar = consumo_total_ms * d["custo_ms"]
    custo_operacional = d["custo_operacional"] * dias
    custo_total = custo_alimentar + custo_operacional

    valor_venda = peso_fin_arroba * d["preco_venda"]
    lucro = valor_venda - (custo_total + d["preco_boi_magro"])
    margem = (lucro / valor_venda) * 100 if valor_venda > 0 else 0

    custo_por_arroba = custo_total / producao_arroba if producao_arroba > 0 else 0
    break_even = (custo_total + d["preco_boi_magro"]) / peso_fin_arroba if peso_fin_arroba > 0 else 0

    ca = consumo_total_ms / ganho_peso if ganho_peso > 0 else 0
    eficiencia = consumo_total_ms / producao_arroba if producao_arroba > 0 else 0
    ganho_carcaca_dia = (producao_arroba * 15) / dias if dias > 0 else 0

    return {
        "Dias": dias,
        "GMD (kg/dia)": gmd,
        "Produção (@)": producao_arroba,
        "Ganho Carcaça (kg/dia)": ganho_carcaca_dia,
        "CA": ca,
        "Eficiência (kg MS/@)": eficiencia,
        "Consumo (% PC)": consumo_pc,
        "Custo Total (R$)": custo_total,
        "Custo/@ (R$)": custo_por_arroba,
        "Valor Venda (R$)": valor_venda,
        "Lucro (R$)": lucro,
        "Margem (%)": margem,
        "Break-even (R$/@)": break_even
    }

# ======================================================
# INPUTS
# ======================================================
def inputs_cenario(nome):
    st.subheader(nome)
    return {
        "data_inicial": st.date_input("Data Inicial", value=date.today(), key=f"di_{nome}"),
        "data_final": st.date_input("Data Final", value=date.today(), key=f"df_{nome}"),
        "peso_inicial": st.number_input("Peso Inicial (kg)", 0.0, key=f"pi_{nome}"),
        "peso_final": st.number_input("Peso Final (kg)", 0.0, key=f"pf_{nome}"),
        "peso_carcaca": st.number_input("Peso Carcaça (kg)", 0.0, key=f"pc_{nome}"),
        "consumo_ms": st.number_input("Consumo MS (kg/dia)", 0.0, key=f"cms_{nome}"),
        "custo_ms": st.number_input("Custo MS (R$/kg)", 0.0, key=f"cmsr_{nome}"),
        "custo_operacional": st.number_input("Custo Operacional (R$/dia)", 0.0, key=f"cop_{nome}"),
        "preco_boi_magro": st.number_input("Preço Boi Magro (R$/cab)", 0.0, key=f"pbm_{nome}"),
        "preco_venda": st.number_input("Preço Venda (R$/@)", 0.0, key=f"pv_{nome}")
    }

# ======================================================
# ABAS
# ======================================================
aba1, aba2, aba3 = st.tabs(["🐂 Cenário 1", "🐂 Cenário 2", "🐂 Cenário 3"])

with aba1:
    d1 = inputs_cenario("C1")
with aba2:
    d2 = inputs_cenario("C2")
with aba3:
    d3 = inputs_cenario("C3")

# ======================================================
# PROCESSAMENTO
# ======================================================
if st.button("📊 Comparar Cenários"):
    r1 = calcular_resultados(d1)
    r2 = calcular_resultados(d2)
    r3 = calcular_resultados(d3)

    df = pd.DataFrame({
        "Indicador": r1.keys(),
        "Cenário 1": r1.values(),
        "Cenário 2": r2.values(),
        "Cenário 3": r3.values()
    })

    st.subheader("📋 Resultados Comparativos")
    st.dataframe(df, use_container_width=True)

    # ================== GRÁFICOS POR INDICADOR
    st.subheader("📈 Gráficos por Indicador")

    graf = pd.DataFrame({
        "Cenário": ["Cenário 1", "Cenário 2", "Cenário 3"],
        "GMD (kg/dia)": [r1["GMD (kg/dia)"], r2["GMD (kg/dia)"], r3["GMD (kg/dia)"]],
        "Ganho Carcaça (kg/dia)": [r1["Ganho Carcaça (kg/dia)"], r2["Ganho Carcaça (kg/dia)"], r3["Ganho Carcaça (kg/dia)"]],
        "Lucro (R$)": [r1["Lucro (R$)"], r2["Lucro (R$)"], r3["Lucro (R$)"]],
        "Custo/@ (R$)": [r1["Custo/@ (R$)"], r2["Custo/@ (R$)"], r3["Custo/@ (R$)"]]
    })

    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(px.bar(graf, x="Cenário", y="GMD (kg/dia)", title="GMD"), use_container_width=True)
    with c2:
        st.plotly_chart(px.bar(graf, x="Cenário", y="Ganho Carcaça (kg/dia)", title="Ganho de Carcaça"), use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        st.plotly_chart(px.bar(graf, x="Cenário", y="Lucro (R$)", title="Lucro"), use_container_width=True)
    with c4:
        st.plotly_chart(px.bar(graf, x="Cenário", y="Custo/@ (R$)", title="Custo por @"), use_container_width=True)

    # ================== EXPORTAÇÃO EXCEL
    st.subheader("📥 Exportar Resultados")
    buffer = BytesIO()
    df.to_excel(buffer, index=False)
    st.download_button("📥 Baixar Excel", buffer.getvalue(), file_name="analise_confinamento.xlsx")
