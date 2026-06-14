import pandas as pd
import os
from datetime import datetime
from utils.produtos_utils import ARQUIVO

ARQUIVO_ENTRADAS = "data/entradas.csv"

def carregar_entradas(nicho=None):
    if os.path.exists(ARQUIVO_ENTRADAS) and os.path.getsize(ARQUIVO_ENTRADAS) > 0:
        df = pd.read_csv(ARQUIVO_ENTRADAS)
        df.columns = [c.strip().title() for c in df.columns]
        
        if "Nicho" not in df.columns:
            df["Nicho"] = "Geral"
            
        if nicho:
            filtro_nicho = df["Nicho"].astype(str).str.strip().str.lower() == str(nicho).strip().lower()
            df = df[filtro_nicho]
            
        return df
    return pd.DataFrame(columns=["Data", "Produto", "Quantidade", "Nicho"])

def registrar_entrada(produto_nome, quantidade, nicho):
    if not os.path.exists(ARQUIVO) or os.path.getsize(ARQUIVO) == 0:
        return False, "Nenhum produto cadastrado no sistema."
        
    df_produtos_todos = pd.read_csv(ARQUIVO)
    df_produtos_todos.columns = [c.strip().title() for c in df_produtos_todos.columns]

    filtro = (df_produtos_todos['Nome'].str.strip().str.lower() == produto_nome.strip().lower()) & \
             (df_produtos_todos['Nicho'].str.strip().str.lower() == nicho.strip().lower())
             
    idx = df_produtos_todos[filtro].index

    if len(idx) == 0:
        return False, "Produto não encontrado neste nicho."

    df_produtos_todos.loc[idx[0], 'Estoque'] += int(quantidade)
    os.makedirs("data", exist_ok=True)
    df_produtos_todos.to_csv(ARQUIVO, index=False)

    nova_entrada = {
        "Data": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Produto": produto_nome,
        "Quantidade": int(quantidade),
        "Nicho": nicho
    }

    if os.path.exists(ARQUIVO_ENTRADAS) and os.path.getsize(ARQUIVO_ENTRADAS) > 0:
        df_entradas = pd.read_csv(ARQUIVO_ENTRADAS)
        df_entradas.columns = [c.strip().title() for c in df_entradas.columns]
    else:
        df_entradas = pd.DataFrame(columns=["Data", "Produto", "Quantidade", "Nicho"])

    df_entradas = pd.concat([df_entradas, pd.DataFrame([nova_entrada])], ignore_index=True)
    df_entradas.to_csv(ARQUIVO_ENTRADAS, index=False)

    return True, f"Entrada de {quantidade} unidades registrada com sucesso."