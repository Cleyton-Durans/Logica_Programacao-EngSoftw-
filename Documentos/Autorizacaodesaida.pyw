import os
import sys
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox, ttk
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas


CLAUSULA_LEGAL = (
    "O DEPOSITÁRIO FIEL DO BEM PERTENCENTE À REAL GRANDEZA DEVERÁ DEVOLVÊ-LO, "
    "OBRIGATORIAMENTE, QUANDO: (I) SOLICITADO PELA REAL GRANDEZA, (II) A "
    "UTILIZAÇÃO POR PARTE DO EMPREGADO NÃO FOR MAIS NECESSÁRIA OU (III) O(A) "
    "PROFISSIONAL PERDER O VÍNCULO COM A ENTIDADE, DEVENDO O BEM SER DEVOLVIDO "
    "EM ATÉ 3 (TRÊS) DIAS ÚTEIS. O DESCUMPRIMENTO DESSA OBRIGAÇÃO IRÁ "
    "CONFIGURAR DANO AO PATRIMÔNIO DA ENTIDADE, AUTORIZANDO A APURAÇÃO DO "
    "VALOR DE MERCADO DO BEM E O CONSEQUENTE DESCONTO NAS VERBAS RESCISÓRIAS, "
    "NOS TERMOS DO ART. 462, § 1º DA CLT."
)


def quebrar_linhas(c, texto, font_name, font_size, max_w):
    c.setFont(font_name, font_size)
    linhas = []
    for paragrafo in str(texto).splitlines() or [""]:
        palavras = paragrafo.split()
        if not palavras:
            linhas.append("")
            continue
        linha_atual = ""
        for palavra in palavras:
            teste = f"{linha_atual} {palavra}".strip()
            if c.stringWidth(teste, font_name, font_size) <= max_w:
                linha_atual = teste
            else:
                if linha_atual:
                    linhas.append(linha_atual)
                linha_atual = palavra
        if linha_atual:
            linhas.append(linha_atual)
    return linhas


def desenhar_cabecalho(c, x, y_top, w, h):
    y0 = y_top - h
    c.setStrokeColor(colors.black)
    c.setLineWidth(1)
    c.rect(x, y0, w, h)

    left_w = 50 * mm
    right_w = 24 * mm
    mid_w = w - left_w - right_w

    c.line(x + left_w, y0, x + left_w, y_top)
    c.line(x + left_w + mid_w, y0, x + left_w + mid_w, y_top)

    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(x + left_w / 2, y_top - 9.5 * mm, "REAL GRANDEZA")
    c.setFont("Helvetica", 6.5)
    c.drawCentredString(x + left_w / 2, y_top - 13.8 * mm, "FUNDAÇÃO DE PREVIDÊNCIA")
    c.drawCentredString(x + left_w / 2, y_top - 17.2 * mm, "E ASSISTÊNCIA SOCIAL")

    c.setFont("Helvetica-Bold", 11.5)
    c.drawCentredString(x + left_w + mid_w / 2, y_top - 9.5 * mm, "AUTORIZAÇÃO DE SAÍDA")
    c.drawCentredString(x + left_w + mid_w / 2, y_top - 15.5 * mm, "DE BENS E MATERIAIS")

    c.setFont("Helvetica-Bold", 9.5)
    c.drawCentredString(x + left_w + mid_w + right_w / 2, y_top - 12.5 * mm, "2ª VIA")

    return y0


def desenhar_campo_texto(c, x, y, w, h, label, valor, font_size=9.5, bold_valor=False, max_linhas=5):
    c.setStrokeColor(colors.black)
    c.setLineWidth(0.8)
    c.rect(x, y, w, h)

    c.setFont("Helvetica-Bold", 7.5)
    c.drawString(x + 2.5 * mm, y + h - 4 * mm, label)

    font_name = "Helvetica-Bold" if bold_valor else "Helvetica"
    linhas = quebrar_linhas(c, valor, font_name, font_size, w - 5 * mm)

    texto_y = y + h - 9.5 * mm
    for linha in linhas[:max_linhas]:
        c.setFont(font_name, font_size)
        c.drawString(x + 2.5 * mm, texto_y, linha)
        texto_y -= 4.5 * mm


def desenhar_clausula(c, x, y, w, h, texto):
    c.setStrokeColor(colors.black)
    c.setLineWidth(0.8)
    c.rect(x, y, w, h)

    font_name = "Helvetica-Bold"
    font_size = 7.4
    linhas = quebrar_linhas(c, texto, font_name, font_size, w - 5 * mm)

    curr_y = y + h - 4.5 * mm
    for linha in linhas:
        if curr_y < y + 2.5 * mm:
            break
        c.setFont(font_name, font_size)
        c.drawString(x + 2.5 * mm, curr_y, linha)
        curr_y -= 3.6 * mm


def desenhar_assinaturas(c, x, y_top, w, h):
    y1 = y_top - h
    col_w = w / 2

    c.setStrokeColor(colors.black)
    c.setLineWidth(0.8)
    c.rect(x, y1, col_w, h)
    c.rect(x + col_w, y1, col_w, h)

    c.line(x + 8 * mm, y1 + 6.5 * mm, x + col_w - 8 * mm, y1 + 6.5 * mm)
    c.setFont("Helvetica", 7.5)
    c.drawCentredString(x + col_w / 2, y1 + 2.5 * mm, "Assinatura do Gerente da Área")

    c.line(x + col_w + 8 * mm, y1 + 6.5 * mm, x + w - 8 * mm, y1 + 6.5 * mm)
    c.drawCentredString(x + col_w + col_w / 2, y1 + 2.5 * mm, "Assinatura do Portador")
    return y1


def gerar_pdf(dados, caminho_saida):
    width, height = A4
    margin_x = 12 * mm
    conteudo_w = width - 2 * margin_x

    # Ocupa aproximadamente 80% da altura da folha A4 com espaçamentos amplos entre linhas.
    altura_alvo = height * 0.80
    top_y = height - ((height - altura_alvo) / 2)
    espaco_linha = 2.6 * mm

    h_cabecalho = 22 * mm
    h_row = 13.5 * mm
    h_desc = 26 * mm
    h_obs = 19 * mm
    h_clausula = 28 * mm
    h_assin = 20 * mm

    c = canvas.Canvas(caminho_saida, pagesize=A4)
    c.setTitle(f"Autorizacao_Saida_{dados['nome'] or 'Documento'}")

    y = desenhar_cabecalho(c, margin_x, top_y, conteudo_w, h_cabecalho)

    y -= espaco_linha + h_row
    w_nome = conteudo_w * 0.50
    w_mat = conteudo_w * 0.20
    w_ger = conteudo_w * 0.30
    desenhar_campo_texto(c, margin_x, y, w_nome, h_row, "Empregado / Portador", dados["nome"], bold_valor=True)
    desenhar_campo_texto(c, margin_x + w_nome, y, w_mat, h_row, "Matrícula", dados["matricula"], bold_valor=True)
    desenhar_campo_texto(c, margin_x + w_nome + w_mat, y, w_ger, h_row, "Gerência", dados["gerencia"], bold_valor=True)

    y -= espaco_linha + h_row
    w_dest = conteudo_w * 0.50
    w_just = conteudo_w * 0.50
    desenhar_campo_texto(c, margin_x, y, w_dest, h_row, "Destino do Material ou Equipamento", dados["destino"])
    desenhar_campo_texto(c, margin_x + w_dest, y, w_just, h_row, "Justificativa", dados["justificativa"], bold_valor=True)

    y -= espaco_linha + h_desc
    desenhar_campo_texto(c, margin_x, y, conteudo_w, h_desc, "Descrição do Material ou Equipamento", dados["descricao"], max_linhas=4)

    y -= espaco_linha + h_obs
    desenhar_campo_texto(c, margin_x, y, conteudo_w, h_obs, "OBS:", dados["obs"], max_linhas=3)

    y -= espaco_linha + h_row
    w_dir = conteudo_w * 0.25
    w_feito = conteudo_w * 0.375
    w_val = conteudo_w * 0.375
    desenhar_campo_texto(c, margin_x, y, w_dir, h_row, "Diretoria", dados["diretoria"])
    desenhar_campo_texto(c, margin_x + w_dir, y, w_feito, h_row, "Feito por:", dados["feito_por"])
    desenhar_campo_texto(c, margin_x + w_dir + w_feito, y, w_val, h_row, "Validado por:", dados["validado_por"])

    y -= espaco_linha + h_row
    desenhar_campo_texto(c, margin_x, y, conteudo_w, h_row, "Data da Emissão", dados["data"], bold_valor=True)

    y -= espaco_linha + h_clausula
    desenhar_clausula(c, margin_x, y, conteudo_w, h_clausula, CLAUSULA_LEGAL)

    y -= espaco_linha
    desenhar_assinaturas(c, margin_x, y, conteudo_w, h_assin)

    c.showPage()
    c.save()


class AplicacaoAutorizacao:
    def __init__(self, root):
        self.root = root
        self.root.title("Real Grandeza | Autorização de Saída")
        self.root.geometry("1160x760")
        self.root.minsize(960, 650)

        self.cores = {
            "bg": "#10141C",
            "card": "#1B2230",
            "input_bg": "#252E3D",
            "border": "#344154",
            "focus": "#4F8EF7",
            "text": "#F1F5F9",
            "muted": "#94A3B8",
            "accent": "#2563EB",
            "accent_hover": "#1D4ED8",
            "success": "#22C55E",
            "btn_sec": "#303B4D",
        }

        self.root.configure(bg=self.cores["bg"])

        estilo = ttk.Style(self.root)
        try:
            estilo.theme_use("clam")
        except tk.TclError:
            pass
        estilo.configure(
            "TCombobox",
            fieldbackground=self.cores["input_bg"],
            background=self.cores["input_bg"],
            foreground=self.cores["text"],
            arrowcolor=self.cores["text"],
            bordercolor=self.cores["border"],
            lightcolor=self.cores["border"],
            darkcolor=self.cores["border"],
            padding=4,
            relief="flat",
        )
        estilo.map(
            "TCombobox",
            fieldbackground=[("readonly", self.cores["input_bg"]), ("!disabled", self.cores["input_bg"])],
            foreground=[("readonly", self.cores["text"]), ("!disabled", self.cores["text"])],
            selectbackground=[("readonly", self.cores["input_bg"])],
            selectforeground=[("readonly", self.cores["text"])],
            background=[("active", self.cores["input_bg"]), ("!disabled", self.cores["input_bg"])],
        )

        self.entries = {}
        self.comboboxes = {}
        self.gerencias_por_diretoria = {
            "DP": ["SEC", "AUD", "ACR", "ACM", "AJR", "ASS-DP"],
            "DA": ["GTI", "GCF", "GAS", "GRH"],
            "DS": ["GBS", "GBP", "GOS", "GEA"],
            "DI": ["GIN"],
            "DO": ["GRP"],
        }

        self.criar_barra_inferior()

        principal = tk.Frame(root, bg=self.cores["bg"])
        principal.pack(fill="both", expand=True, padx=14, pady=10)
        principal.grid_columnconfigure(0, weight=1)
        principal.grid_columnconfigure(1, weight=0)
        principal.grid_rowconfigure(0, weight=1)

        esquerda = tk.Frame(principal, bg=self.cores["bg"])
        esquerda.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        container = tk.Frame(esquerda, bg=self.cores["bg"])
        container.pack(fill="both", expand=True)

        canvas_ui = tk.Canvas(
            container,
            bg=self.cores["bg"],
            highlightthickness=0,
            bd=0,
        )
        scrollbar = tk.Scrollbar(
            container,
            orient="vertical",
            command=canvas_ui.yview,
        )

        self.frame = tk.Frame(
            canvas_ui,
            bg=self.cores["bg"],
            padx=6,
            pady=4,
        )
        self.frame.bind(
            "<Configure>",
            lambda e: canvas_ui.configure(
                scrollregion=canvas_ui.bbox("all")
            ),
        )

        janela_canvas = canvas_ui.create_window(
            (0, 0),
            window=self.frame,
            anchor="nw",
        )
        canvas_ui.bind(
            "<Configure>",
            lambda e: canvas_ui.itemconfig(
                janela_canvas,
                width=e.width,
            ),
        )
        canvas_ui.configure(yscrollcommand=scrollbar.set)

        canvas_ui.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.criar_painel_lateral(principal)
        self.criar_campos()

    def criar_painel_lateral(self, parent):
        painel = tk.Frame(
            parent,
            bg=self.cores["card"],
            width=280,
            padx=12,
            pady=10,
            highlightbackground=self.cores["border"],
            highlightthickness=1,
        )
        painel.grid(row=0, column=1, sticky="ns")
        painel.grid_propagate(False)

        tk.Label(
            painel,
            text="REAL GRANDEZA",
            bg=self.cores["card"],
            fg="#60A5FA",
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w")

        tk.Label(
            painel,
            text="CENTRAL DE CONTROLE",
            bg=self.cores["card"],
            fg=self.cores["muted"],
            font=("Segoe UI", 8),
        ).pack(anchor="w", pady=(1, 8))

        status = tk.Frame(painel, bg="#163B2A", padx=8, pady=6)
        status.pack(fill="x")
        tk.Label(
            status,
            text="●  SISTEMA DISPONÍVEL",
            bg="#163B2A",
            fg="#4ADE80",
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w")

        def secao(texto):
            tk.Label(
                painel,
                text=texto,
                bg=self.cores["card"],
                fg=self.cores["text"],
                font=("Segoe UI", 9, "bold"),
                anchor="w",
            ).pack(fill="x", pady=(10, 4))

        def item(codigo, texto):
            linha = tk.Frame(painel, bg=self.cores["card"])
            linha.pack(fill="x", pady=2)
            tk.Label(
                linha,
                text=codigo,
                bg=self.cores["card"],
                fg="#60A5FA",
                font=("Segoe UI", 9, "bold"),
            ).pack(side="left", padx=(0, 6))
            tk.Label(
                linha,
                text=texto,
                bg=self.cores["card"],
                fg=self.cores["muted"],
                font=("Segoe UI", 9),
                wraplength=215,
                justify="left",
            ).pack(side="left", fill="x")

        secao("INFORMAÇÕES DO PROCESSO")
        item("01", "Identificação completa do colaborador.")
        item("02", "Descrição dos bens e equipamentos.")
        item("03", "Destino e justificativa da saída.")
        item("04", "Validação dos responsáveis.")

        secao("ORIENTAÇÕES")
        orientacoes = [
            "Preencha os dados do colaborador.",
            "Confira a descrição dos equipamentos.",
            "Verifique os responsáveis pela autorização.",
            "Gere o PDF para impressão e assinatura.",
        ]
        for texto in orientacoes:
            tk.Label(
                painel,
                text="• " + texto,
                bg=self.cores["card"],
                fg=self.cores["muted"],
                font=("Segoe UI", 9),
                wraplength=245,
                justify="left",
            ).pack(anchor="w", pady=1.5)

        secao("DOCUMENTAÇÃO")
        tk.Label(
            painel,
            text=(
                "O documento gerado deverá ser conferido e assinado "
                "conforme o procedimento interno."
            ),
            bg=self.cores["card"],
            fg=self.cores["muted"],
            font=("Segoe UI", 9),
            wraplength=245,
            justify="left",
        ).pack(anchor="w")

        tk.Label(
            painel,
            text="REAL GRANDEZA\nTecnologia e Controle",
            bg=self.cores["card"],
            fg="#64748B",
            font=("Segoe UI", 8),
            justify="left",
        ).pack(anchor="w", pady=(12, 0))

    def criar_barra_inferior(self):
        barra = tk.Frame(
            self.root,
            bg="#1B2230",
            height=62,
            padx=18,
            pady=8,
            highlightbackground=self.cores["border"],
            highlightthickness=1,
        )
        barra.pack(side="bottom", fill="x")
        barra.pack_propagate(False)

        tk.Label(
            barra,
            text="Real Grandeza | Controle de Saída de Bens",
            bg="#1B2230",
            fg=self.cores["muted"],
            font=("Segoe UI", 9),
        ).pack(side="left", pady=6)

        botoes = tk.Frame(barra, bg="#1B2230")
        botoes.pack(side="right")

        tk.Button(
            botoes,
            text="Limpar Campos",
            command=self.limpar_campos,
            bg=self.cores["btn_sec"],
            fg=self.cores["text"],
            activebackground=self.cores["border"],
            activeforeground="#FFFFFF",
            relief="flat",
            font=("Segoe UI", 9),
            padx=14,
            pady=7,
            cursor="hand2",
        ).pack(side="left", padx=5)

        tk.Button(
            botoes,
            text="GERAR PDF",
            command=self.ao_gerar_pdf,
            bg=self.cores["accent"],
            fg="#FFFFFF",
            activebackground=self.cores["accent_hover"],
            activeforeground="#FFFFFF",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=22,
            pady=7,
            cursor="hand2",
        ).pack(side="left", padx=5)

    def criar_secao(self, parent, titulo):
        sec = tk.LabelFrame(
            parent,
            text=f" {titulo} ",
            bg=self.cores["card"],
            fg=self.cores["text"],
            font=("Segoe UI", 9, "bold"),
            bd=1,
            relief="solid",
            padx=12,
            pady=8,
            labelanchor="nw",
        )
        sec.pack(fill="x", pady=(0, 9))
        return sec

    def estilizar_input(self, widget):
        widget.configure(
            bg=self.cores["input_bg"],
            fg=self.cores["text"],
            insertbackground="#FFFFFF",
            highlightthickness=1,
            highlightbackground=self.cores["border"],
            highlightcolor=self.cores["focus"],
            relief="flat",
        )

    def colocar_entry(self, parent, row, col, rotulo, chave, valor_inicial="", dica="", label_w=14):
        celula = tk.Frame(parent, bg=self.cores["card"])
        celula.grid(row=row, column=col, sticky="ew", pady=4, padx=(0, 12) if col == 0 else 0)
        celula.columnconfigure(1, weight=1)

        lbl = tk.Label(
            celula,
            text=rotulo,
            bg=self.cores["card"],
            fg=self.cores["text"],
            font=("Segoe UI", 9),
            anchor="w",
            width=label_w,
        )
        lbl.grid(row=0, column=0, sticky="w", padx=(0, 8))

        entry = tk.Entry(
            celula,
            font=("Segoe UI", 9, "bold" if chave in ("nome", "matricula", "data") else "normal"),
        )
        entry.insert(0, valor_inicial)
        self.estilizar_input(entry)
        entry.grid(row=0, column=1, sticky="ew", ipady=3)

        if dica:
            tk.Label(
                celula,
                text=dica,
                bg=self.cores["card"],
                fg=self.cores["muted"],
                font=("Segoe UI", 8),
            ).grid(row=0, column=2, sticky="w", padx=(6, 0))

        self.entries[chave] = entry
        return entry

    def colocar_select(self, parent, row, col, rotulo, chave, opcoes, valor_inicial="", readonly=True, label_w=14):
        celula = tk.Frame(parent, bg=self.cores["card"])
        celula.grid(row=row, column=col, sticky="ew", pady=4, padx=(0, 12) if col == 0 else 0)
        celula.columnconfigure(1, weight=1)

        lbl = tk.Label(
            celula,
            text=rotulo,
            bg=self.cores["card"],
            fg=self.cores["text"],
            font=("Segoe UI", 9),
            anchor="w",
            width=label_w,
        )
        lbl.grid(row=0, column=0, sticky="w", padx=(0, 8))

        combo = ttk.Combobox(
            celula,
            values=opcoes,
            state="readonly" if readonly else "normal",
            font=("Segoe UI", 9),
        )
        combo.set(valor_inicial)
        combo.grid(row=0, column=1, sticky="ew")
        self.comboboxes[chave] = combo
        self.entries[chave] = combo
        return combo

    def atualizar_gerencias(self, _evento=None):
        diretoria = self.comboboxes["diretoria"].get()
        combo_gerencia = self.comboboxes["gerencia"]
        opcoes = self.gerencias_por_diretoria.get(diretoria, [])
        combo_gerencia["values"] = opcoes
        if combo_gerencia.get() not in opcoes:
            combo_gerencia.set("")

    def criar_campos(self):
        topo = tk.Frame(self.frame, bg=self.cores["bg"])
        topo.pack(fill="x", pady=(0, 8))

        topo_esq = tk.Frame(topo, bg=self.cores["bg"])
        topo_esq.pack(side="left", fill="x", expand=True)

        tk.Label(
            topo_esq,
            text="Autorização de Saída de Bens e Materiais",
            bg=self.cores["bg"],
            fg=self.cores["text"],
            font=("Segoe UI", 13, "bold"),
            anchor="w",
        ).pack(anchor="w")

        tk.Label(
            topo_esq,
            text="Real Grandeza — Preencha os campos na ordem do formulário A4",
            bg=self.cores["bg"],
            fg=self.cores["muted"],
            font=("Segoe UI", 9),
            anchor="w",
        ).pack(anchor="w", pady=(1, 0))

        topo_dir = tk.Frame(topo, bg=self.cores["bg"])
        topo_dir.pack(side="right")

        data_hora = datetime.now().strftime("%d/%m/%Y %H:%M")
        tk.Label(
            topo_dir,
            text=data_hora,
            bg=self.cores["bg"],
            fg=self.cores["accent"],
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor="e")

        data_hoje = datetime.now().strftime("%d/%m/%Y")

        # Linha 1: Empregado / Portador | Matrícula | Diretoria | Gerência
        sec_l1 = self.criar_secao(self.frame, "Identificação do Colaborador")
        sec_l1.columnconfigure(0, weight=4)
        sec_l1.columnconfigure(1, weight=1)
        sec_l1.columnconfigure(2, weight=1)
        sec_l1.columnconfigure(3, weight=1)

        self.colocar_entry(sec_l1, 0, 0, "Empregado / Portador:", "nome", "", label_w=18)
        self.colocar_entry(sec_l1, 0, 1, "Matrícula:", "matricula", "", label_w=10)

        diretoria = self.colocar_select(
            sec_l1, 0, 2, "Diretoria:", "diretoria",
            ["DP", "DA", "DS", "DI", "DO"], label_w=10,
        )
        self.colocar_select(
            sec_l1, 0, 3, "Gerência:", "gerencia",
            [], valor_inicial="", label_w=10,
        )
        diretoria.bind("<<ComboboxSelected>>", self.atualizar_gerencias)

        # Linha 2: Destino | Justificativa
        sec_l2 = self.criar_secao(self.frame, "Saída do Material")
        sec_l2.columnconfigure(0, weight=1)
        sec_l2.columnconfigure(1, weight=1)

        self.colocar_select(
            sec_l2, 0, 0, "Destino do Material ou Equipamento:", "destino",
            ["Disponível para o colaborador", "Home Office", "Residência do colaborador"], label_w=28,
        )
        self.colocar_entry(sec_l2, 0, 1, "Justificativa:", "justificativa", "", label_w=13)

        # Linha 3: Descrição do Material (campo grande)
        sec_desc = self.criar_secao(self.frame, "Descrição do Material ou Equipamento")
        linha_desc = tk.Frame(sec_desc, bg=self.cores["card"])
        linha_desc.pack(fill="x")

        self.txt_descricao = tk.Text(linha_desc, height=4, font=("Segoe UI", 9), padx=6, pady=4)
        self.estilizar_input(self.txt_descricao)
        self.txt_descricao.pack(fill="x")

        # Linha 4: OBS (campo grande)
        sec_obs = self.criar_secao(self.frame, "Observações (OBS)")
        linha_obs = tk.Frame(sec_obs, bg=self.cores["card"])
        linha_obs.pack(fill="x")

        self.txt_obs = tk.Text(linha_obs, height=3, font=("Segoe UI", 9), padx=6, pady=4)
        self.estilizar_input(self.txt_obs)
        self.txt_obs.pack(fill="x")

        # Linha 5: Feito por | Validado por
        sec_l5 = self.criar_secao(self.frame, "Responsáveis pela Autorização")
        sec_l5.columnconfigure(0, weight=1)
        sec_l5.columnconfigure(1, weight=1)

        self.colocar_select(
            sec_l5, 0, 0, "Feito por:", "feito_por",
            ["Cleyton Durans", "Tatiana Silva", "Robson de Mesquita", "Anderson Aglay"],
            label_w=10,
        )
        self.colocar_select(
            sec_l5, 0, 1, "Validado por:", "validado_por",
            ["Leonardo Dominguês"], valor_inicial="Leonardo Dominguês",
            label_w=12,
        )

        # Linha 6: Data da Emissão
        sec_data = self.criar_secao(self.frame, "Data da Emissão")
        self.colocar_entry(sec_data, 0, 0, "Data da Emissão:", "data", data_hoje, dica="DD/MM/AAAA", label_w=16)

    def limpar_campos(self):
        for chave, entry in self.entries.items():
            if chave in self.comboboxes:
                if chave == "validado_por":
                    entry.set("Leonardo Dominguês")
                else:
                    entry.set("")
            else:
                entry.delete(0, tk.END)
                if chave == "data":
                    entry.insert(0, datetime.now().strftime("%d/%m/%Y"))
        self.txt_descricao.delete("1.0", tk.END)
        self.txt_obs.delete("1.0", tk.END)

    def ao_gerar_pdf(self):
        dados = {chave: entry.get().strip() for chave, entry in self.entries.items()}
        dados["descricao"] = self.txt_descricao.get("1.0", tk.END).strip()
        dados["obs"] = self.txt_obs.get("1.0", tk.END).strip()

        nome_limpo = "_".join(dados["nome"].split()) or "Autorizacao_Saida"
        nome_sugerido = f"Autorizacao_{nome_limpo}.pdf"

        caminho_saida = filedialog.asksaveasfilename(
            title="Salvar PDF",
            initialfile=nome_sugerido,
            defaultextension=".pdf",
            filetypes=[("Arquivos PDF", "*.pdf")],
        )
        if not caminho_saida:
            return

        try:
            gerar_pdf(dados, caminho_saida)
            messagebox.showinfo("Sucesso", f"PDF gerado com sucesso em:\n{caminho_saida}")
            if sys.platform.startswith("win") and os.path.exists(caminho_saida):
                os.startfile(caminho_saida)
        except Exception as erro:
            messagebox.showerror("Erro ao gerar PDF", str(erro))


if __name__ == "__main__":
    root = tk.Tk()
    app = AplicacaoAutorizacao(root)
    root.mainloop()
