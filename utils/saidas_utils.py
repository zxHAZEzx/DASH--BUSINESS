import pandas as pd
import os
from datetime import datetime
from utils.produtos_utils import ARQUIVO

ARQUIVO_SAIDAS = "data/saidas.csv"

def carregar_saidas(nicho=None):
    if os.path.exists(ARQUIVO_SAIDAS) and os.path.getsize(ARQUIVO_SAIDAS) > 0:
        try:
            df = pd.read_csv(ARQUIVO_SAIDAS)
            if "Nicho" not in df.columns:
                df["Nicho"] = "Geral"
            if nicho:
                df = df[df["Nicho"] == nicho]
            return df
        except:
            return pd.DataFrame()
    return pd.DataFrame()

def registrar_saida(produto_nome, quantidade, nicho):
    if not os.path.exists(ARQUIVO) or os.path.getsize(ARQUIVO) == 0:
        return False, "Nenhum produto cadastrado no sistema."
        
    df_produtos_todos = pd.read_csv(ARQUIVO)
    if "Nicho" not in df_produtos_todos.columns:
        df_produtos_todos["Nicho"] = "Geral"

    filtro = (df_produtos_todos['Nome'] == produto_nome) & (df_produtos_todos['Nicho'] == nicho)
    idx = df_produtos_todos[filtro].index

    if len(idx) == 0:
        return False, "Produto não encontrado neste nicho."

    estoque_atual = df_produtos_todos.loc[idx[0], 'Estoque']
    if quantidade > estoque_atual:
        return False, f"Quantidade indisponível. Existem apenas {estoque_atual} unidades."

    df_produtos_todos.loc[idx[0], 'Estoque'] -= int(quantidade)
    df_produtos_todos.to_csv(ARQUIVO, index=False)

    preco_venda = df_produtos_todos.loc[idx[0], 'Preço Venda']
    preco_compra = df_produtos_todos.loc[idx[0], 'Preço Compra']
    lucro = (preco_venda - preco_compra) * quantidade
    total_venda = preco_venda * quantidade

    nova_saida = {
        "Data": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Produto": produto_nome,
        "Quantidade": quantidade,
        "Total Venda": total_venda,
        "Lucro": lucro,
        "Nicho": nicho
    }

    if os.path.exists(ARQUIVO_SAIDAS) and os.path.getsize(ARQUIVO_SAIDAS) > 0:
        df_saidas = pd.read_csv(ARQUIVO_SAIDAS)
        if "Nicho" not in df_saidas.columns:
            df_saidas["Nicho"] = "Geral"
    else:
        df_saidas = pd.DataFrame()

    df_saidas = pd.concat([df_saidas, pd.DataFrame([nova_saida])], ignore_index=True)
    df_saidas.to_csv(ARQUIVO_SAIDAS, index=False)

    return True, "Registro de saída efetuado com sucesso."