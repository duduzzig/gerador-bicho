import streamlit as st
import random
import pandas as pd

# Configuração da Página
st.set_page_config(page_title="Gerador Estratégico Bicho", page_icon="🐅", layout="centered")

# --- LÓGICA DO GERADOR (Baseada na sua solicitação) ---
class GeradorEstrategicoBicho:
    def __init__(self):
        self.grupos = {
            1: "Avestruz", 2: "Águia", 3: "Burro", 4: "Borboleta", 5: "Cachorro",
            6: "Cabra", 7: "Carneiro", 8: "Camelo", 9: "Cobra", 10: "Coelho",
            11: "Cavalo", 12: "Elefante", 13: "Galo", 14: "Gato", 15: "Jacaré",
            16: "Leão", 17: "Macaco", 18: "Porco", 19: "Pavão", 20: "Peru",
            21: "Touro", 22: "Tigre", 23: "Urso", 24: "Veado", 25: "Vaca"
        }
        self.dezena_para_grupo = {}
        for grupo, nome in self.grupos.items():
            inicio = (grupo - 1) * 4 + 1
            for i in range(4):
                val = inicio + i
                if val > 99: val = 0
                self.dezena_para_grupo[val] = (grupo, nome)

    def obter_grupo(self, milhar_str):
        dezena = int(milhar_str[-2:])
        return self.dezena_para_grupo.get(dezena, (0, "Inválido"))

    def gerar_por_soma(self, soma_alvo, quantidade):
        resultados = []
        tentativas = 0
        while len(resultados) < quantidade and tentativas < 5000:
            d1 = random.randint(0, 9)
            d2 = random.randint(0, 9)
            d3 = random.randint(0, 9)
            soma_parcial = d1 + d2 + d3
            d4 = soma_alvo - soma_parcial
            
            if 0 <= d4 <= 9:
                milhar = f"{d1}{d2}{d3}{d4}"
                if milhar not in [r['milhar'] for r in resultados]:
                    grupo_id, nome_bicho = self.obter_grupo(milhar)
                    resultados.append({
                        "Milhar": milhar,
                        "Dezena": milhar[-2:],
                        "Grupo": grupo_id,
                        "Bicho": nome_bicho,
                        "Soma": soma_alvo,
                        "Estratégia": f"Soma {soma_alvo}"
                    })
            tentativas += 1
        return resultados

    def gerar_por_linha(self, passo, quantidade):
        resultados = []
        while len(resultados) < quantidade:
            inicio = random.randint(0, 9)
            digitos = []
            valido = True
            for i in range(4):
                val = inicio + (i * passo)
                if val > 9 or val < 0:
                    valido = False
                    break
                digitos.append(val)
            
            if valido:
                milhar = "".join(map(str, digitos))
                if random.choice([True, False]):
                    milhar = milhar[::-1] # Inverte para variar
                
                grupo_id, nome_bicho = self.obter_grupo(milhar)
                entry = {
                    "Milhar": milhar,
                    "Dezena": milhar[-2:],
                    "Grupo": grupo_id,
                    "Bicho": nome_bicho,
                    "Soma": sum(int(d) for d in milhar),
                    "Estratégia": f"Linha (+{passo})"
                }
                if entry not in resultados:
                    resultados.append(entry)
            
            # Fallback se a linha pura falhar muito (gera linhas de dezenas)
            if len(resultados) < quantidade and not valido:
                 d_base = random.randint(1, 24)
                 d2 = (d_base + passo) % 25
                 if d2 == 0: d2 = 25
                 dz1 = (d_base - 1) * 4 + 1
                 dz2 = (d2 - 1) * 4 + 1
                 milhar = f"{dz1:02d}{dz2:02d}"
                 grupo_id, nome_bicho = self.obter_grupo(milhar)
                 resultados.append({
                    "Milhar": milhar,
                    "Dezena": milhar[-2:],
                    "Grupo": grupo_id,
                    "Bicho": nome_bicho,
                    "Soma": sum(int(d) for d in milhar),
                    "Estratégia": f"Linha Grupo (+{passo})"
                 })
        return resultados[:quantidade]

# --- INTERFACE DO USUÁRIO ---
gerador = GeradorEstrategicoBicho()

st.title("🐅 Gerador Estratégico Universal")
st.markdown("Gere palpites baseados em **fórmulas de soma** e **linhas matemáticas**.")

st.sidebar.header("Configurações")
tipo_estrategia = st.sidebar.selectbox(
    "Escolha a Estratégia",
    ["Soma dos Dígitos", "Linhas Matemáticas", "Misto (Ambas)"]
)

quantidade = st.sidebar.slider("Quantidade de Palpites", 1, 20, 5)
btn_gerar = st.sidebar.button("GERAR PALPITES AGORA", type="primary")

if btn_gerar:
    dados_finais = []
    
    if tipo_estrategia == "Soma dos Dígitos":
        soma_min = st.sidebar.number_input("Soma Mínima", 0, 36, 14)
        soma_max = st.sidebar.number_input("Soma Máxima", 0, 36, 18)
        soma_alvo = random.randint(int(soma_min), int(soma_max))
        st.info(f"Gerando para soma alvo: **{soma_alvo}**")
        dados_finais = gerador.gerar_por_soma(soma_alvo, quantidade)
        
    elif tipo_estrategia == "Linhas Matemáticas":
        passo = st.sidebar.selectbox("Passo da Linha", [1, 2, 3, 4])
        st.info(f"Gerando linhas com passo: **{passo}**")
        dados_finais = gerador.gerar_por_linha(passo, quantidade)
        
    else: # Misto
        soma_alvo = random.randint(14, 18)
        passo = random.choice([1, 2])
        metade = quantidade // 2
        dados_soma = gerador.gerar_por_soma(soma_alvo, metade if metade > 0 else 1)
        dados_linha = gerador.gerar_por_linha(passo, quantidade - len(dados_soma))
        dados_finais = dados_soma + dados_linha

    if dados_finais:
        df = pd.DataFrame(dados_finais)
        st.success(f"{len(dados_finais)} palpites gerados com sucesso!")
        
        # Exibição formatada
        st.dataframe(
            df.style.format({'Grupo': '{:.0f}'}),
            use_container_width=True,
            hide_index=True
        )
        
        # Botão de Download
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Baixar em CSV",
            data=csv,
            file_name='palpites_bicho.csv',
            mime='text/csv',
        )
    else:
        st.error("Não foi possível gerar palpites com esses critérios. Tente alterar os parâmetros.")

st.markdown("---")
st.caption("Desenvolvido com lógica matemática aplicada. Use com responsabilidade.")
