import customtkinter as ctk
import json
import os
from tkinter import messagebox

# Configurações de tema para ficar moderno e colorido
ctk.set_appearance_mode("Dark") 
ctk.set_default_color_theme("blue")

ARQUIVO_JSON = "gibis.json"

# Paleta de cores vibrantes para os cards
CORES_CARDS = ["#E63946", "#F4A261", "#2A9D8F", "#264653", "#8338EC", "#3A86FF", "#FF006E", "#FB5607"]

class AppGibis(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Catálogo de Gibis - Luan")
        self.geometry("1100x750")
        self.minsize(800, 600)

        # Variáveis de Paginação
        self.itens_por_pagina = 16
        self.pagina_atual = 0
        self.dados_filtrados = []

        # Configurando o grid principal
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self.dados_gibis = self.carregar_dados()
        self.dados_filtrados = self.dados_gibis.copy()

        self.criar_interface()
        self.renderizar_cards()

    def carregar_dados(self):
        if not os.path.exists(ARQUIVO_JSON):
            with open(ARQUIVO_JSON, "w", encoding="utf-8") as f:
                json.dump([], f)
            return []
        with open(ARQUIVO_JSON, "r", encoding="utf-8") as f:
            return json.load(f)

    def salvar_dados(self):
        with open(ARQUIVO_JSON, "w", encoding="utf-8") as f:
            json.dump(self.dados_gibis, f, indent=4, ensure_ascii=False)

    def criar_interface(self):
        # ================= PAINEL LATERAL (Formulário) =================
        self.sidebar = ctk.CTkFrame(self, width=300, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        ctk.CTkLabel(self.sidebar, text="Cadastrar Gibi", font=ctk.CTkFont(size=24, weight="bold")).pack(pady=(20, 20))

        self.entry_titulo = ctk.CTkEntry(self.sidebar, placeholder_text="Título do Gibi", width=260)
        self.entry_titulo.pack(pady=10)

        self.entry_volume = ctk.CTkEntry(self.sidebar, placeholder_text="Volume", width=260)
        self.entry_volume.pack(pady=10)

        self.entry_edicao = ctk.CTkEntry(self.sidebar, placeholder_text="Número da Edição", width=260)
        self.entry_edicao.pack(pady=10)

        self.entry_paginas = ctk.CTkEntry(self.sidebar, placeholder_text="Qtd. de Páginas", width=260)
        self.entry_paginas.pack(pady=10)

        self.entry_editora = ctk.CTkEntry(self.sidebar, placeholder_text="Editora", width=260)
        self.entry_editora.pack(pady=10)

        btn_salvar = ctk.CTkButton(self.sidebar, text="Adicionar Gibi", fg_color="#2A9D8F", hover_color="#21867a", command=self.adicionar_gibi)
        btn_salvar.pack(pady=20)

        # ================= ÁREA PRINCIPAL =================
        self.main_area = ctk.CTkFrame(self, fg_color="transparent")
        self.main_area.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.main_area.grid_rowconfigure(1, weight=1)
        self.main_area.grid_columnconfigure(0, weight=1)

        # Barra de Busca
        self.frame_busca = ctk.CTkFrame(self.main_area, fg_color="transparent")
        self.frame_busca.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        self.frame_busca.grid_columnconfigure(0, weight=1)

        self.entry_busca = ctk.CTkEntry(self.frame_busca, placeholder_text="Buscar por Título ou Editora...")
        self.entry_busca.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        
        btn_buscar = ctk.CTkButton(self.frame_busca, text="Buscar", command=self.buscar_gibis, width=100)
        btn_buscar.grid(row=0, column=1)

        btn_limpar = ctk.CTkButton(self.frame_busca, text="Limpar", fg_color="#E63946", hover_color="#c42f3a", command=self.limpar_busca, width=100)
        btn_limpar.grid(row=0, column=2, padx=(10, 15))

        # Contador de Dados (Lado Direito)
        self.label_total = ctk.CTkLabel(self.frame_busca, text="Total: 0", font=("Arial", 16, "bold"), text_color="#3A86FF")
        self.label_total.grid(row=0, column=3)

        # Área dos Cards (Scrollable)
        self.scroll_cards = ctk.CTkScrollableFrame(self.main_area)
        self.scroll_cards.grid(row=1, column=0, sticky="nsew")
        
        for i in range(4): 
            self.scroll_cards.grid_columnconfigure(i, weight=1)

        # ================= BARRA DE PAGINAÇÃO =================
        self.frame_paginacao = ctk.CTkFrame(self.main_area, fg_color="transparent")
        self.frame_paginacao.grid(row=2, column=0, pady=(10, 0))

        self.btn_anterior = ctk.CTkButton(self.frame_paginacao, text="◀ Anterior", width=100, command=self.pagina_anterior)
        self.btn_anterior.pack(side="left", padx=10)

        self.label_paginacao = ctk.CTkLabel(self.frame_paginacao, text="Página 1", font=("Arial", 14, "bold"))
        self.label_paginacao.pack(side="left", padx=20)

        self.btn_proximo = ctk.CTkButton(self.frame_paginacao, text="Próximo ▶", width=100, command=self.proxima_pagina)
        self.btn_proximo.pack(side="left", padx=10)

    # ================= FUNCIONALIDADES CRUD =================
    def adicionar_gibi(self):
        titulo = self.entry_titulo.get().strip()
        volume = self.entry_volume.get().strip()
        edicao = self.entry_edicao.get().strip()
        paginas = self.entry_paginas.get().strip()
        editora = self.entry_editora.get().strip()

        if not titulo or not editora:
            messagebox.showwarning("Aviso", "Título e Editora são obrigatórios!")
            return

        novo_gibi = {
            "titulo": titulo,
            "volume": volume,
            "edicao": edicao,
            "paginas": paginas,
            "editora": editora
        }

        self.dados_gibis.append(novo_gibi)
        self.salvar_dados()
        self.limpar_formulario()
        self.dados_filtrados = self.dados_gibis.copy()
        self.renderizar_cards()

    def deletar_gibi(self, gibi_objeto):
        resposta = messagebox.askyesno("Confirmar", "Deseja realmente excluir este gibi?")
        if resposta:
            self.dados_gibis.remove(gibi_objeto)
            self.salvar_dados()
            self.dados_filtrados = self.dados_gibis.copy()
            self.renderizar_cards()

    def editar_gibi(self, gibi):
        janela_edicao = ctk.CTkToplevel(self)
        janela_edicao.title(f"Editar - {gibi['titulo']}")
        janela_edicao.geometry("400x450")
        janela_edicao.transient(self)
        
        ctk.CTkLabel(janela_edicao, text="Editar Gibi", font=("Arial", 20, "bold")).pack(pady=15)

        e_titulo = ctk.CTkEntry(janela_edicao, width=300); e_titulo.insert(0, gibi['titulo']); e_titulo.pack(pady=10)
        e_volume = ctk.CTkEntry(janela_edicao, width=300); e_volume.insert(0, gibi['volume']); e_volume.pack(pady=10)
        e_edicao = ctk.CTkEntry(janela_edicao, width=300); e_edicao.insert(0, gibi['edicao']); e_edicao.pack(pady=10)
        e_paginas = ctk.CTkEntry(janela_edicao, width=300); e_paginas.insert(0, gibi['paginas']); e_paginas.pack(pady=10)
        e_editora = ctk.CTkEntry(janela_edicao, width=300); e_editora.insert(0, gibi['editora']); e_editora.pack(pady=10)

        def salvar_edicao():
            gibi['titulo'] = e_titulo.get()
            gibi['volume'] = e_volume.get()
            gibi['edicao'] = e_edicao.get()
            gibi['paginas'] = e_paginas.get()
            gibi['editora'] = e_editora.get()
            self.salvar_dados()
            self.renderizar_cards()
            janela_edicao.destroy()

        ctk.CTkButton(janela_edicao, text="Salvar Alterações", fg_color="#3A86FF", command=salvar_edicao).pack(pady=20)

    # ================= PAGINAÇÃO E BUSCA =================
    def proxima_pagina(self):
        if (self.pagina_atual + 1) * self.itens_por_pagina < len(self.dados_filtrados):
            self.pagina_atual += 1
            self.renderizar_cards()

    def pagina_anterior(self):
        if self.pagina_atual > 0:
            self.pagina_atual -= 1 
            self.renderizar_cards()

    def buscar_gibis(self):
        termo = self.entry_busca.get().lower()
        self.dados_filtrados = [g for g in self.dados_gibis if termo in g['titulo'].lower() or termo in g['editora'].lower()]
        self.pagina_atual = 0
        self.renderizar_cards()

    def limpar_busca(self):
        self.entry_busca.delete(0, ctk.END)
        self.dados_filtrados = self.dados_gibis.copy()
        self.pagina_atual = 0
        self.renderizar_cards()

    def limpar_formulario(self):
        for entry in [self.entry_titulo, self.entry_volume, self.entry_edicao, self.entry_paginas, self.entry_editora]:
            entry.delete(0, ctk.END)

    def renderizar_cards(self):
        for widget in self.scroll_cards.winfo_children():
            widget.destroy()

        # Atualizar contador de dados
        self.label_total.configure(text=f"Total: {len(self.dados_filtrados)}")

        # Cálculo do fatiamento para paginação
        inicio = self.pagina_atual * self.itens_por_pagina
        fim = inicio + self.itens_por_pagina
        gibis_pagina = self.dados_filtrados[inicio:fim]

        # Atualizar labels e botões de paginação
        total_paginas = max(1, (len(self.dados_filtrados) + self.itens_por_pagina - 1) // self.itens_por_pagina)
        self.label_paginacao.configure(text=f"Página {self.pagina_atual + 1} de {total_paginas}")
        
        self.btn_anterior.configure(state="normal" if self.pagina_atual > 0 else "disabled")
        self.btn_proximo.configure(state="normal" if fim < len(self.dados_filtrados) else "disabled")

        coluna = 0
        linha = 0
        max_colunas = 4 

        for i, gibi in enumerate(gibis_pagina):
            cor_card = CORES_CARDS[(inicio + i) % len(CORES_CARDS)]

            card = ctk.CTkFrame(self.scroll_cards, fg_color=cor_card, corner_radius=15, height=180)
            card.grid(row=linha, column=coluna, padx=10, pady=10, sticky="nsew")
            card.grid_propagate(False)

            ctk.CTkLabel(card, text=gibi['titulo'], font=("Arial", 16, "bold"), text_color="white", wraplength=180).pack(pady=(10, 5), padx=10)
            
            info_text = f"Vol: {gibi['volume']} | Ed: {gibi['edicao']}\nPágs: {gibi['paginas']}\nEd: {gibi['editora']}"
            ctk.CTkLabel(card, text=info_text, font=("Arial", 12), text_color="white").pack(pady=5)

            frame_botoes = ctk.CTkFrame(card, fg_color="transparent")
            frame_botoes.pack(side="bottom", pady=10)

            ctk.CTkButton(frame_botoes, text="Editar", width=60, height=24, fg_color="#ffffff", text_color="black", hover_color="#e0e0e0", 
                          command=lambda g=gibi: self.editar_gibi(g)).pack(side="left", padx=5)

            ctk.CTkButton(frame_botoes, text="Excluir", width=60, height=24, fg_color="#1a1a1a", text_color="white", hover_color="#000000", 
                          command=lambda g=gibi: self.deletar_gibi(g)).pack(side="right", padx=5)

            coluna += 1
            if coluna >= max_colunas:
                coluna = 0
                linha += 1

if __name__ == "__main__":
    app = AppGibis()
    app.mainloop()
