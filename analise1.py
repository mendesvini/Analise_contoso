#%%
import pandas as pd
import streamlit as st
import plotly.express as px

cadastro_produtos = pd.read_csv('Contoso - Cadastro Produtos.csv', sep=';')
canais_venda = pd.read_csv('Contoso - Canais de Venda.csv', sep=';')
categorias = pd.read_csv('Contoso - Categorias.csv', sep=';')
clientes = pd.read_csv('Contoso - Clientes.csv', sep=';')
localidades = pd.read_csv('Contoso - Localidades.csv', sep=';')
lojas = pd.read_csv('Contoso - Lojas.csv', sep=';')
promocoes = pd.read_csv('Contoso - Promocoes.csv', sep=';')
subcategorias = pd.read_csv('Contoso - Subcategorias.csv', sep=';')
vendas_2017 = pd.read_csv('Contoso - Vendas  - 2017.csv', sep=';')
vendas_2018 = pd.read_csv('Contoso - Vendas  - 2018.csv', sep=';')
vendas_2019 = pd.read_csv('Contoso - Vendas  - 2019.csv', sep=';')

pd.set_option('display.float_format', '{:.2f}'.format)
vendas_total = pd.concat([vendas_2017, vendas_2018, vendas_2019],ignore_index=True)
# %%

def limpar_converter_melhorado(col):
    # 1. Remove espaços em branco
    col = col.astype(str).str.strip()
    
    # 2. Substitui strings de erro por valores nulos reais do pandas
    col = col.replace(['', 'null', 'None', 'nan', 'NaN'], pd.NA)
    
    # 3. Conversão inteligente
    # format='mixed' permite que o pandas lide com múltiplos formatos na mesma coluna
    return pd.to_datetime(col, format='mixed', errors='coerce')

# Aplicação
vendas_total['Data da Venda'] = limpar_converter_melhorado(vendas_total['Data da Venda'])
vendas_total['Data do Envio'] = limpar_converter_melhorado(vendas_total['Data do Envio'])

clientes['Data de Nascimento'] = pd.to_datetime(clientes['Data de Nascimento'],format='ISO8601')
hoje = pd.Timestamp.today()

clientes['Idade'] = (hoje - clientes['Data de Nascimento']).dt.days // 365


# %%
vendasFaturamento = vendas_total[['ID Produto','Data da Venda','Quantidade Vendida','Quantidade Devolvida']].merge(cadastro_produtos[['ID Produto','Nome da Marca','Custo Unitario','Preco Unitario','ID Subcategoria']],on='ID Produto').merge(subcategorias[['ID Subcategoria','ID Categoria']],on='ID Subcategoria').merge(categorias[['ID Categoria','Categoria do Produto']],on='ID Categoria')
# %%

vendasFaturamento['Ano'] = vendasFaturamento['Data da Venda'].dt.year
vendasFaturamento['Mes'] = vendasFaturamento['Data da Venda'].dt.month_name()
# %%

vendasFaturamento

# %%
vendasFaturamento['Faturamento'] = (
    vendasFaturamento['Quantidade Vendida'] * vendasFaturamento['Preco Unitario']
)

vendasFaturamento['Custo Total'] = (
    vendasFaturamento['Quantidade Vendida'] * vendasFaturamento['Custo Unitario']
)

vendasFaturamento['Lucro'] = (
    vendasFaturamento['Faturamento'] - vendasFaturamento['Custo Total']
)
# %%
st.sidebar.title('Filtros')

ano_selecionado = st.sidebar.selectbox(
    'Selecione o Ano:',
    sorted(vendasFaturamento['Ano'].dropna().unique())
)

df_filtrado = vendasFaturamento[vendasFaturamento['Ano'] == ano_selecionado]
# %%
faturamento_total = df_filtrado['Faturamento'].sum()
lucro_total = df_filtrado['Lucro'].sum()
margem = (lucro_total / faturamento_total) * 100 if faturamento_total != 0 else 0

col1, col2, col3 = st.columns(3)

col1.metric('💰 Faturamento', f'R$ {faturamento_total:,.2f}')
col2.metric('📈 Lucro', f'R$ {lucro_total:,.2f}')
col3.metric('📊 Margem (%)', f'{margem:.2f}%')
# %%
faturamento_mes = df_filtrado.groupby('Mes')['Faturamento'].sum().reset_index()

fig_mes = px.line(
    faturamento_mes,
    x='Mes',
    y='Faturamento',
    title='Faturamento por Mês'
)

st.plotly_chart(fig_mes)
# %%
faturamento_marca = (df_filtrado.groupby('Nome da Marca')['Faturamento'].sum().reset_index())

fig_marca = px.bar(
    faturamento_marca.sort_values(by='Faturamento', ascending=True),
    x='Faturamento',
    y='Nome da Marca',
    title='Faturamento por Marca',
    orientation='h'
)

st.plotly_chart(fig_marca)
# %%
categoria_vendida = (
    df_filtrado.groupby('Categoria do Produto')['Quantidade Vendida']
    .sum()
    .reset_index()
    .sort_values(by='Quantidade Vendida', ascending=False)
)

top_categoria = categoria_vendida.iloc[0]

st.subheader('🏆 Categoria mais vendida')
st.write(f"{top_categoria['Categoria do Produto']} ({top_categoria['Quantidade Vendida']} unidades)")
# %%
