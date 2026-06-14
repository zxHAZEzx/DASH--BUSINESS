import os

ARQUIVO_NICHOS = "data/nichos.txt"

def carregar_nichos_customizados():
    if os.path.exists(ARQUIVO_NICHOS) and os.path.getsize(ARQUIVO_NICHOS) > 0:
        with open(ARQUIVO_NICHOS, "r", encoding="utf-8") as f:
            return [linha.strip() for linha in f if linha.strip()]
    return []

def salvar_nicho_customizado(nome_nicho):
    nome_limpo = nome_nicho.strip()
    nichos_existentes = carregar_nichos_customizados()
    padroes = ["informática", "literatura", "automobilismo"]
    
    if nome_limpo.lower() not in padroes and nome_limpo.lower() not in [n.lower() for n in nichos_existentes]:
        os.makedirs(os.path.dirname(ARQUIVO_NICHOS), exist_ok=True)
        with open(ARQUIVO_NICHOS, "a", encoding="utf-8") as f:
            f.write(nome_limpo + "\n")
        return True
    return False

def obter_termo_estoque(nicho):
    if not nicho:
        return "Estoque"
    n = str(nicho).lower().strip()
    if n in ["literatura", "livros", "livraria", "biblioteca"]:
        return "Acervo Literário"
    elif n in ["automobilismo", "carros", "motos", "veículos", "oficina"]:
        return "Inventário de Peças"
    elif n in ["informática", "eletrônicos", "tecnologia", "computadores"]:
        return "Inventário de Equipamentos"
    elif n in ["roupas", "moda", "vestuário", "boutique", "loja"]:
        return "Catálogo de Peças"
    elif n in ["alimentos", "restaurante", "mercado", "supermercado", "padaria"]:
        return "Despensa e Abastecimento"
    elif n in ["farmácia", "medicamentos", "drogaria"]:
        return "Inventário Farmacêutico"
    return "Estoque"