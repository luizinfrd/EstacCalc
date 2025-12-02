import streamlit as st
import pandas as pd
from scipy.stats import kurtosis, skew, mode
import altair as alt
import numpy as np

# --- Configuração da Página ---
st.set_page_config(
    page_title="Calculadora Estatística",
    page_icon="📊",
    layout="wide"
)

# --- Título e Descrição ---
st.title("📊 Calculadora de Estatística Descritiva")
st.write("Faça o upload de um arquivo CSV ou Excel para calcular automaticamente as estatísticas descritivas das colunas numéricas.")

# --- Upload do Arquivo ---
uploaded_file = st.file_uploader("Escolha um arquivo (CSV ou Excel)", type=["csv", "xls", "xlsx"])

if uploaded_file is not None:
    try:
        # --- Carregamento dos Dados ---
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        else:
            # Requer a instalação da biblioteca 'openpyxl'
            df = pd.read_excel(uploaded_file)

        st.success("Arquivo carregado com sucesso!")

        # Exibe uma prévia dos dados
        st.subheader("Prévia dos Dados (Primeiras 5 linhas)")
        st.dataframe(df.head())

        # --- Seleção das Colunas ---
        # Filtra apenas colunas numéricas para os cálculos
        numeric_cols = df.select_dtypes(include=np.number).columns.tolist()

        if not numeric_cols:
            st.warning("Nenhuma coluna numérica encontrada no arquivo. A estatística descritiva só pode ser calculada em números.")
            st.stop()

        # Permite ao usuário selecionar colunas específicas ou todas
        selected_cols = st.multiselect(
            "Selecione as colunas numéricas para analisar:",
            options=numeric_cols,
            default=numeric_cols
        )

        if not selected_cols:
            st.info("Por favor, selecione pelo menos uma coluna para calcular.")
        else:
            # --- Visualização do Rol ---
            with st.expander("Visualização dos Dados Ordenados (Rol)"):
                st.markdown("Abaixo estão os dados de cada coluna selecionada, ordenados do menor para o maior (Rol). Valores ausentes foram removidos.")
                for col in selected_cols:
                    st.markdown(f"**Rol para a coluna: `{col}`**")
                    # Ordena os dados, remove NaNs e converte para uma lista de strings
                    rol_data = df[col].dropna().sort_values()
                    rol_text = ", ".join(rol_data.astype(str).tolist())
                    # Usa um st.text_area para exibir os dados de forma compacta e com rolagem
                    st.text_area(
                        label=f"Valores ordenados para {col}",
                        value=rol_text,
                        height=100,
                        key=f"rol_{col}"
                    )

            st.subheader("Resultados da Estatística Descritiva")

            # --- Cálculo e Exibição das Estatísticas ---
            
            # 1. Resumo Rápido com Pandas describe()
            st.markdown("### Resumo Rápido")
            st.dataframe(df[selected_cols].describe())

            # 2. Estatísticas Detalhadas
            st.markdown("### Estatísticas Detalhadas")
            
            # Prepara um dicionário para armazenar os resultados
            stats_dict = {
                "Contagem (N)": df[selected_cols].count(),
                "Valores Únicos": df[selected_cols].nunique(),
                "Média": df[selected_cols].mean().round(3),
                "Mediana (Q2)": df[selected_cols].median().round(3),
                "Moda": df[selected_cols].apply(lambda x: mode(x, keepdims=True).mode[0] if not x.isnull().all() else np.nan),
                "Desvio Padrão": df[selected_cols].std().round(3),
                "Variância": df[selected_cols].var().round(3),
                "Quantil 25% (Q1)": df[selected_cols].quantile(0.25).round(3),
                "Quantil 50% (Q2)": df[selected_cols].quantile(0.50).round(3),
                "Quantil 75% (Q3)": df[selected_cols].quantile(0.75).round(3),
            }

            # Converte o dicionário em um DataFrame para melhor visualização
            stats_df = pd.DataFrame(stats_dict)
            st.dataframe(stats_df)

            # --- Botão de Download ---
            # Converte o DataFrame para CSV em memória, pronto para download
            csv = stats_df.to_csv(index=True).encode('utf-8')
            st.download_button(
                label="Baixar Estatísticas como CSV",
                data=csv,
                file_name='estatisticas_descritivas.csv',
                mime='text/csv',
            )

            # --- Visualização (Histogramas) ---
            st.subheader("Distribuição das Variáveis (Histogramas)")
            
            for col in selected_cols:
                st.markdown(f"#### Histograma para: **{col}**")
                
                # Cria um histograma interativo com Altair
                chart = alt.Chart(df).mark_bar(binSpacing=0).encode(
                    alt.X(f"{col}:Q", bin=alt.Bin(maxbins=30), title=col),
                    alt.Y('count()', title="Contagem"),
                    tooltip=[alt.X(f"{col}:Q", bin=True), 'count()']
                ).interactive()
                
                st.altair_chart(chart, use_container_width=True)


    except Exception as e:
        st.error(f"Ocorreu um erro ao processar o arquivo: {e}")
        st.error("Verifique se o formato do arquivo está correto (CSV ou Excel) e se possui um cabeçalho válido.")

else:
    st.info("Aguardando o upload de um arquivo...")