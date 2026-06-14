import os
import pandas as pd

ARQUIVO = "data/produtos.csv"

def carregar_produtos(nicho):
    if not os.path.exists(ARQUIVO) or os.path.getsize(ARQUIVO) == 0:
        return pd.DataFrame()
    df = pd.read_csv(ARQUIVO)
    if "Nicho" in df.columns:
        return df[df["Nicho"] == nicho]
    return df

def salvar_produto(nome, marca, categoria, preco_compra, preco_venda, estoque, nicho):
    os.makedirs("data", exist_ok=True)
    novo_produto = {
        "Nome": nome, 
        "Marca": marca, 
        "Categoria": categoria,
        "Preço Compra": preco_compra, 
        "Preço Venda": preco_venda,
        "Estoque": estoque, 
        "Nicho": nicho
    }
    
    if os.path.exists(ARQUIVO) and os.path.getsize(ARQUIVO) > 0:
        df = pd.read_csv(ARQUIVO)
        if "Nicho" not in df.columns:
            df["Nicho"] = "Geral"
    else:
        df = pd.DataFrame(columns=["Nome", "Marca", "Categoria", "Preço Compra", "Preço Venda", "Estoque", "Nicho"])
    
    df = pd.concat([df, pd.DataFrame([novo_produto])], ignore_index=True)
    df.to_csv(ARQUIVO, index=False)

def atualizar_produto(nome_original, nome, marca, categoria, preco_compra, preco_venda, estoque, nicho):
    if os.path.exists(ARQUIVO) and os.path.getsize(ARQUIVO) > 0:
        df = pd.read_csv(ARQUIVO)
        filtro = (df["Nome"] == nome_original) & (df["Nicho"] == nicho)
        idx = df[filtro].index
        
        if len(idx) > 0:
            df.loc[idx[0], "Nome"] = nome
            df.loc[idx[0], "Marca"] = marca
            df.loc[idx[0], "Categoria"] = categoria
            df.loc[idx[0], "Preço Compra"] = preco_compra
            df.loc[idx[0], "Preço Venda"] = preco_venda
            df.loc[idx[0], "Estoque"] = estoque
            df.to_csv(ARQUIVO, index=False)
            return True
    return False

def excluir_produto(nome, nicho):
    if os.path.exists(ARQUIVO) and os.path.getsize(ARQUIVO) > 0:
        df = pd.read_csv(ARQUIVO)
        filtro_manter = ~((df["Nome"] == nome) & (df["Nicho"] == nicho))
        df_atualizado = df[filtro_manter]
        
        if len(df_atualizado) < len(df):
            df_atualizado.to_csv(ARQUIVO, index=False)
            return True
    return False

def valor_total_estoque(nicho):
    df = carregar_produtos(nicho)
    if not df.empty:
        return (df["Preço Compra"] * df["Estoque"]).sum()
    return 0.0

def produto_mais_caro(nicho):
    df = carregar_produtos(nicho)
    if not df.empty:
        return df.loc[df["Preço Venda"].idxmax()]["Nome"]
    return "-"

def menor_estoque(nicho):
    df = carregar_produtos(nicho)
    if not df.empty:
        return df.loc[df["Estoque"].idxmin()]["Nome"]
    return "-"