"""Interface gráfica: tema escuro, menu lateral, nota geral e explicações curtas."""
import platform
import queue
import re
import socket
import threading
import tkinter as tk
import webbrowser
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from tkinter import font as tkfont

from . import __version__, acoes, analise, apresentacao, atalhos, historico, monitor, relatorio, tema
from .coleta import coletar_tudo
from .coletores import inicializacao, limpeza, processos
from .tema import (BG, BORDA, COR, DESTAQUE, FONTE, MENU, PAINEL, PAINEL2, SUAVE, TEXTO, Anel, BarrasNota, Botao,
                   Cartao, Grafico, Rolavel, cor_por_uso, criar_texto, escrever)

PAGINAS = ["Resumo", "Inicialização", "Discos", "Bateria", "Energia", "Temperatura", "Rede", "Sistema", "Segurança",
           "Hardware", "Monitoramento", "Processos", "Limpeza", "Ferramentas", "Histórico", "Relatório"]
PAGINAS_TEXTO = ["Inicialização", "Discos", "Bateria", "Energia", "Temperatura", "Rede", "Sistema", "Segurança", "Hardware",
                 "Processos", "Relatório"]
# Botões de atalho mostrados dentro de cada página (só os que existem no sistema atual)
ATALHOS_PAGINA = {
    "Inicialização": ["inicializacao"], "Discos": ["armazenamento", "disco"], "Rede": ["rede"],
    "Sistema": ["atualizacoes", "dispositivos", "eventos"], "Energia": ["eventos"], "Segurança": ["seguranca"], "Processos": ["tarefas"],
}
# Ícones do menu (fonte Segoe MDL2 Assets do Windows; no Mac o menu fica só com o texto)
ICONES = {
    "Resumo": 0xE80F, "Inicialização": 0xE7E8, "Discos": 0xEDA2, "Bateria": 0xE83F, "Energia": 0xE945,
    "Temperatura": 0xE9CA, "Rede": 0xE701, "Sistema": 0xE770, "Segurança": 0xEA18, "Hardware": 0xE950,
    "Monitoramento": 0xE9D9, "Processos": 0xE9F5, "Limpeza": 0xEA99, "Ferramentas": 0xE90F,
    "Histórico": 0xE81C, "Relatório": 0xE9F9,
}
# Faixa de status do Resumo (cada uma leva à página correspondente)
AREAS_STATUS = ["Energia", "Temperatura", "Bateria", "Discos", "Rede", "Segurança", "Sistema"]
DURACOES = ["30 segundos", "1 minuto", "2 minutos", "5 minutos", "10 minutos"]

# Explicações curtas, só para o usuário entender o que está vendo.
EXPLICACAO = {
    "nota": "Resume todos os testes. Quanto mais alta, mais saudável o computador.",
    "problemas": "Só o que está atrapalhando o desempenho, com a sugestão de como resolver.",
    "computador": "Dados básicos desta máquina.",
    "cpu": "O processador faz os cálculos. Perto de 100% por muito tempo deixa tudo lento.",
    "ram": "Memória de trabalho. Quando enche, o sistema usa o disco e fica lento.",
    "disco": "Espaço usado no disco principal. Com menos de 10% livre, o computador desacelera.",
    "Inicialização": "Programas que abrem sozinhos ao ligar e quanto tempo o sistema levou para iniciar. Quanto mais programas, mais demora.",
    "Discos": "SSD é muito mais rápido que HD. A saúde indica se o disco está falhando.",
    "Bateria": "Saúde é quanto da capacidade original ainda resta. Abaixo de 80%, a duração cai bastante.",
    "Energia": "Desligamentos inesperados dos últimos 30 dias e a causa provável de cada um, e se o carregador está oscilando.",
    "Temperatura": "Calor demais faz o processador reduzir a velocidade (o computador fica lento) e pode desligar a máquina.",
    "Rede": "Latência é o tempo de resposta (menor é melhor). DNS traduz o nome de um site em endereço.",
    "Sistema": "Atualizações pendentes, dispositivos com driver com defeito e erros graves recentes (telas azuis, desligamentos).",
    "Segurança": "Antivírus e firewall protegem contra vírus e invasões. Desligados ou desatualizados, o computador fica exposto.",
    "Hardware": "As peças do computador. Útil para saber o que dá para melhorar e para abrir chamados.",
    "Ferramentas": "Atalhos para as ferramentas do sistema. Eles só abrem os programas, não mudam nada.",
    "Monitoramento": "Acompanha o computador por um tempo para pegar picos que um teste rápido perde.",
    "Processos": "Programas que mais usam processador e memória neste momento.",
    "Limpeza": "Arquivos temporários ocupam espaço e podem ser apagados com segurança.",
    "Relatório": "Todos os resultados, no mesmo texto do arquivo salvo.",
    "Histórico": "A nota de cada diagnóstico feito neste computador e o que mudou desde o anterior. Fica salvo só aqui.",
}
VAZIO = {
    "Inicialização": "Execute o diagnóstico para ver os programas que abrem com o sistema.",
    "Discos": "Execute o diagnóstico para ver tipo e saúde dos discos.",
    "Bateria": "Execute o diagnóstico para ver a bateria.",
    "Energia": "Execute o diagnóstico para ver os desligamentos inesperados.",
    "Temperatura": "Execute o diagnóstico para ver as temperaturas.",
    "Sistema": "Execute o diagnóstico para ver atualizações, drivers e erros recentes.",
    "Segurança": "Execute o diagnóstico para ver antivírus e firewall.",
    "Hardware": "Execute o diagnóstico para ver as peças do computador.",
    "Rede": "Execute o diagnóstico para testar a rede.",
    "Processos": "Execute o diagnóstico para ver os processos que mais consomem.",
    "Relatório": "Execute o diagnóstico para gerar o relatório completo.",
}
TITULO_CARTAO = {
    "Inicialização": "Programas que abrem com o sistema",
    "Discos": "Discos e partições",
    "Bateria": "Estado da bateria",
    "Energia": "Desligamentos inesperados e carregador",
    "Temperatura": "Temperaturas e velocidade do processador",
    "Sistema": "Atualizações, drivers e erros recentes",
    "Segurança": "Antivírus e firewall",
    "Hardware": "Peças do computador",
    "Rede": "Teste de rede",
    "Processos": "Maiores consumidores",
    "Relatório": "Relatório completo",
}


class JanelaLista(tk.Toplevel):
    """Janela com uma lista de itens, cada um com um botão de ação (ex.: Desativar, Encerrar)."""

    def __init__(self, master, titulo, explicacao):
        super().__init__(master, bg=PAINEL)
        self.title(titulo)
        f = escala_da_tela(master)
        self.geometry(f"{int(620 * f)}x{int(520 * f)}")
        self.minsize(int(480 * f), int(360 * f))
        self.transient(master)
        tk.Label(self, text=titulo.upper(), font=(FONTE, 11, "bold"), fg=TEXTO, bg=PAINEL, anchor="w").pack(
            fill="x", padx=18, pady=(16, 2))
        exp = tk.Label(self, text=explicacao, font=(FONTE, 9), fg=SUAVE, bg=PAINEL, anchor="w", justify="left")
        exp.pack(fill="x", padx=18)
        exp.bind("<Configure>", lambda e: exp.configure(wraplength=max(e.width - 4, 200)))
        self.aviso = tk.Label(self, text="", font=(FONTE, 9, "bold"), bg=PAINEL, anchor="w", justify="left")
        self.aviso.pack(fill="x", padx=18, pady=(8, 0))
        self.aviso.bind("<Configure>", lambda e: self.aviso.configure(wraplength=max(e.width - 4, 200)))
        self.area = Rolavel(self)
        self.area.pack(fill="both", expand=True, padx=18, pady=12)
        Botao(self, "Fechar", self.destroy).pack(side="bottom", anchor="e", padx=18, pady=(0, 14))

    def mensagem(self, texto, ok=True):
        self.aviso.configure(text=texto, fg=COR["ok"] if ok else COR["atencao"])

    def preencher(self, linhas):
        """linhas: [(título, detalhe, rótulo do botão ou None, comando)]"""
        for w in self.area.interior.winfo_children():
            w.destroy()
        for titulo, detalhe, rotulo, cmd in linhas:
            linha = tk.Frame(self.area.interior, bg=PAINEL)
            linha.pack(fill="x", pady=5)
            if rotulo:
                Botao(linha, rotulo, cmd).pack(side="right", padx=(8, 4))
            tk.Label(linha, text=titulo, font=(FONTE, 10, "bold"), fg=TEXTO, bg=PAINEL, anchor="w").pack(fill="x")
            tk.Label(linha, text=detalhe, font=(FONTE, 8), fg=SUAVE, bg=PAINEL, anchor="w").pack(fill="x")
            tk.Frame(self.area.interior, bg=BORDA, height=1).pack(fill="x")


class App:
    def __init__(self, root):
        self.root = root
        self.dados = None
        self.fila = queue.Queue()
        self.parar_ev = threading.Event()
        self.ao_fim = None
        self.aba_final = "Resumo"
        self.pagina_atual = None
        self.itens_limpeza = None
        self.vars_limpeza = {}
        self.textos, self.paginas, self.menu_itens = {}, {}, {}
        self.registrar_historico = False
        self.niveis_area, self.chips, self.destaque_area = {}, {}, None
        self.historico = historico.do_computador(historico.carregar(), socket.gethostname())

        root.title(f"Diagnóstico v{__version__}")
        # Tamanho da janela acompanha a escala da tela (125%, 150%), sem passar do tamanho do monitor
        self.escala = f = escala_da_tela(root)
        tela_l, tela_a = root.winfo_screenwidth(), root.winfo_screenheight()
        root.geometry(f"{min(int(1120 * f), int(tela_l * 0.94))}x{min(int(740 * f), int(tela_a * 0.88))}")
        root.minsize(min(int(1040 * f), int(tela_l * 0.9)), min(int(640 * f), int(tela_a * 0.85)))
        root.configure(bg=BG)
        tema.aplicar_estilo(root)
        root.columnconfigure(1, weight=1)
        root.rowconfigure(0, weight=1)

        self._criar_menu()
        self.principal = tk.Frame(root, bg=BG)
        self.principal.grid(row=0, column=1, sticky="nsew")
        self.principal.columnconfigure(0, weight=1)
        self.principal.rowconfigure(2, weight=1)
        self._criar_cabecalho()
        tk.Frame(self.principal, bg=BORDA, height=1).grid(row=1, column=0, sticky="ew", padx=24)
        self.area = tk.Frame(self.principal, bg=BG)
        self.area.grid(row=2, column=0, sticky="nsew", padx=24, pady=(16, 0))
        self.area.columnconfigure(0, weight=1)
        self.area.rowconfigure(0, weight=1)
        self._criar_rodape()

        self._criar_resumo()
        for nome in PAGINAS_TEXTO:
            self._criar_pagina_texto(nome)
        self._criar_monitoramento()
        self._criar_limpeza()
        self._criar_ferramentas()
        self._criar_historico()
        self.mostrar_pagina("Resumo")

    # ================= estrutura =================
    def _criar_menu(self):
        menu = tk.Frame(self.root, bg=MENU, width=int(214 * self.escala))
        menu.grid(row=0, column=0, sticky="ns")
        menu.pack_propagate(False)
        tk.Label(menu, text="DIAGNÓSTICO", fg=DESTAQUE, bg=MENU, font=(FONTE, 14, "bold"),
                 anchor="w").pack(fill="x", padx=22, pady=(20, 0))
        tk.Label(menu, text="do seu computador", fg=SUAVE, bg=MENU, font=(FONTE, 9),
                 anchor="w").pack(fill="x", padx=22, pady=(0, 14))
        icones = tema.fonte_icones(self.root)
        for nome in PAGINAS:
            linha = tk.Frame(menu, bg=MENU, cursor="hand2")
            linha.pack(fill="x")
            barra = tk.Frame(linha, bg=MENU, width=3)
            barra.pack(side="left", fill="y")
            icone = tk.Label(linha, text=chr(ICONES[nome]) if icones else "", bg=MENU, fg=SUAVE,
                             font=(icones or FONTE, 11), width=2, padx=0, cursor="hand2")
            icone.pack(side="left", padx=(14, 0))
            ponto = tk.Label(linha, text="●", bg=MENU, fg=MENU, font=(FONTE, 9), padx=14, cursor="hand2")
            ponto.pack(side="right")
            rot = tk.Label(linha, text=nome, bg=MENU, fg=SUAVE, font=(FONTE, 10), anchor="w",
                           padx=8, pady=6, cursor="hand2")
            rot.pack(side="left", fill="x", expand=True)
            for w in (linha, rot, barra, icone, ponto):
                w.bind("<Button-1>", lambda _e, n=nome: self.mostrar_pagina(n))
                w.bind("<Enter>", lambda _e, n=nome: self._hover(n, True))
                w.bind("<Leave>", lambda _e, n=nome: self._hover(n, False))
            self.menu_itens[nome] = (linha, barra, rot, icone, ponto)
        self.versao_menu = tk.Label(menu, text=f"v{__version__}", fg=SUAVE, bg=MENU, font=(FONTE, 8), anchor="w")
        self.versao_menu.pack(side="bottom", fill="x", padx=22, pady=16)
        self._pady_menu = 6
        menu.bind("<Configure>", lambda e: self._compactar_menu(e.height))

    def _compactar_menu(self, altura):
        """Diminui o espaçamento do menu quando a janela é baixa (ou a fonte é grande), para nenhum item sumir."""
        primeira = next(iter(self.menu_itens.values()))[0]
        topo = primeira.winfo_y() or 90
        linha = tkfont.Font(family=FONTE, size=10, weight="bold").metrics("linespace")
        disponivel = altura - topo - self.versao_menu.winfo_reqheight() - 24
        for pady in (6, 5, 4, 3, 2, 1):
            if len(self.menu_itens) * (linha + 2 * pady + 2) <= disponivel:
                break
        if pady != self._pady_menu:
            self._pady_menu = pady
            for _l, _b, rot, _i, _p in self.menu_itens.values():
                rot.configure(pady=pady)

    def _hover(self, nome, dentro):
        if nome != self.pagina_atual:
            _l, _b, rot, icone, _p = self.menu_itens[nome]
            cor = TEXTO if dentro else SUAVE
            rot.configure(fg=cor)
            icone.configure(fg=cor)

    def _atualizar_alertas(self, achados):
        """Bolinha amarela/vermelha no menu, faixa de status e destaque do problema mais grave no Resumo."""
        pior = analise.pior_por_area(achados)
        self.niveis_area = pior
        for nome, (linha, _b, _r, _i, ponto) in self.menu_itens.items():
            nivel = pior.get(nome)
            ponto.configure(fg=COR[nivel] if nivel in ("atencao", "falha") else linha.cget("bg"))
        for area, (_chip, rot) in self.chips.items():
            nivel = pior.get(area)
            rot.configure(fg=COR.get(nivel, COR["neutro"]))
        graves = [a for a in achados if a["nivel"] == "falha"]
        if graves:
            a = graves[0]
            extra = f"  (+{len(graves) - 1} crítico(s))" if len(graves) > 1 else ""
            self.lbl_destaque.configure(text=f"CRÍTICO: {a['titulo']}{extra}  ·  clique para ver o que fazer")
            self.destaque_area = a.get("area")
            self.faixa_destaque.grid()
        else:
            self.faixa_destaque.grid_remove()

    def _criar_cabecalho(self):
        cab = tk.Frame(self.principal, bg=BG)
        cab.grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 16))
        esq = tk.Frame(cab, bg=BG)
        esq.pack(side="left")
        self.btn_rodar = Botao(esq, "EXECUTAR DIAGNÓSTICO", self.executar, primario=True)
        self.btn_rodar.pack(side="left")
        self.btn_salvar = Botao(esq, "Salvar relatório", self.salvar)
        self.btn_salvar.pack(side="left", padx=10)
        self.btn_salvar.configure(state="disabled")
        self.btn_copiar = Botao(esq, "Copiar p/ chamado", self.copiar_chamado)
        self.btn_copiar.pack(side="left")
        self.btn_copiar.configure(state="disabled")
        self.esq_cabecalho = esq
        self._tam_titulo = 18
        cab.bind("<Configure>", lambda _e: self._ajustar_titulo())
        self.titulo = tk.Label(cab, text="RESUMO", fg=TEXTO, bg=BG, font=(FONTE, 18, "bold"))
        self.titulo.pack(side="right")

    def _criar_rodape(self):
        rod = tk.Frame(self.principal, bg=BG)
        rod.grid(row=3, column=0, sticky="ew", padx=24, pady=(8, 14))
        self.status = tk.Label(rod, text="Pronto.", fg=SUAVE, bg=BG, font=(FONTE, 9), anchor="w")
        self.status.pack(side="left")
        self.barra = ttk.Progressbar(rod, mode="determinate", length=240)
        self.barra.pack(side="right")

    def _nova_pagina(self, nome):
        f = tk.Frame(self.area, bg=BG)
        f.grid(row=0, column=0, sticky="nsew")
        f.grid_remove()
        self.paginas[nome] = f
        return f

    def mostrar_pagina(self, nome):
        for f in self.paginas.values():
            f.grid_remove()
        self.paginas[nome].grid()
        for n, (linha, barra, rot, icone, ponto) in self.menu_itens.items():
            ativo = n == nome
            fundo = "#1a1c20" if ativo else MENU
            for w in (linha, rot, icone, ponto):
                w.configure(bg=fundo)
            rot.configure(fg="white" if ativo else SUAVE, font=(FONTE, 10, "bold" if ativo else "normal"))
            icone.configure(fg=DESTAQUE if ativo else SUAVE)
            nivel = self.niveis_area.get(n)
            ponto.configure(fg=COR[nivel] if nivel in ("atencao", "falha") else fundo)
            barra.configure(bg=DESTAQUE if ativo else MENU)
        self.pagina_atual = nome
        self.titulo.configure(text=nome.upper())
        self._ajustar_titulo()

    def _ajustar_titulo(self):
        """Diminui a fonte do título da página até caber ao lado dos botões (nomes longos e janela estreita)."""
        cab = self.titulo.master
        livre = cab.winfo_width() - self.esq_cabecalho.winfo_reqwidth() - 20
        if livre < 40:
            return
        texto = self.titulo.cget("text")
        for tam in (18, 17, 16, 15, 14, 13, 12, 11, 10):
            if tkfont.Font(family=FONTE, size=tam, weight="bold").measure(texto) <= livre:
                break
        if tam != self._tam_titulo:
            self._tam_titulo = tam
            self.titulo.configure(font=(FONTE, tam, "bold"))

    # ================= páginas =================
    def _medidor(self, pai, linha, coluna, titulo, explicacao, padx):
        c = Cartao(pai, titulo, explicacao)
        c.grid(row=linha, column=coluna, sticky="nsew", padx=padx, pady=(8, 0))
        anel = Anel(c.corpo, 92)
        anel.pack(side="left", padx=(0, 16))
        det = tk.Label(c.corpo, text="Execute o diagnóstico.", fg=SUAVE, bg=PAINEL, font=(FONTE, 9),
                       anchor="w", justify="left")
        det.pack(side="left", fill="x", expand=True)
        det.bind("<Configure>", lambda e, w=det: w.configure(wraplength=max(e.width - 4, 100)))
        return anel, det

    def _criar_resumo(self):
        pagina = self._nova_pagina("Resumo")
        pagina.columnconfigure(0, weight=1)
        pagina.rowconfigure(0, weight=1)
        self._criar_boas_vindas(pagina)

        p = self.painel_resumo = tk.Frame(pagina, bg=BG)
        p.grid(row=0, column=0, sticky="nsew")
        p.grid_remove()
        for c in range(3):
            p.columnconfigure(c, weight=1, uniform="r")
        p.rowconfigure(2, weight=1, uniform="l")
        p.rowconfigure(3, weight=1, uniform="l")

        self.faixa_destaque = tk.Frame(p, bg="#3a1d1f", highlightthickness=1, highlightbackground=COR["falha"],
                                       cursor="hand2")
        self.faixa_destaque.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 8))
        self.lbl_destaque = tk.Label(self.faixa_destaque, text="", bg="#3a1d1f", fg="#ffb4ae",
                                     font=(FONTE, 9, "bold"), anchor="w", justify="left", padx=12, pady=7,
                                     cursor="hand2")
        self.lbl_destaque.pack(fill="x")
        self.lbl_destaque.bind("<Configure>", lambda e: self.lbl_destaque.configure(wraplength=max(e.width - 24, 200)))
        for w in (self.faixa_destaque, self.lbl_destaque):
            w.bind("<Button-1>", lambda _e: self.destaque_area and self.mostrar_pagina(self.destaque_area))
        self.faixa_destaque.grid_remove()

        faixa = tk.Frame(p, bg=BG)
        faixa.grid(row=1, column=0, columnspan=3, sticky="ew", pady=(0, 8))
        for area in AREAS_STATUS:
            chip = tk.Frame(faixa, bg=PAINEL, highlightthickness=1, highlightbackground=BORDA, cursor="hand2")
            chip.pack(side="left", padx=(0, 6), fill="x", expand=True)
            rot = tk.Label(chip, text=f"●  {area}", bg=PAINEL, fg=COR["neutro"], font=(FONTE, 9, "bold"),
                           pady=5, cursor="hand2")
            rot.pack(fill="x")
            for w in (chip, rot):
                w.bind("<Button-1>", lambda _e, a=area: self.mostrar_pagina(a))
            self.chips[area] = (chip, rot)

        c = Cartao(p, "Nota geral", EXPLICACAO["nota"])
        c.grid(row=2, column=0, sticky="nsew", padx=(0, 8))
        self.anel_nota = Anel(c.corpo, 96)
        self.anel_nota.pack(side="left", padx=(0, 12))
        lado = tk.Frame(c.corpo, bg=PAINEL)
        lado.pack(side="left", fill="both", expand=True)
        self.lbl_nota = tk.Label(lado, text="SEM ANÁLISE", fg=COR["neutro"], bg=PAINEL,
                                 font=(FONTE, 15, "bold"), anchor="w")
        self.lbl_nota.pack(fill="x", pady=(2, 2))
        self._tam_nota = 15
        self.lbl_nota.bind("<Configure>", lambda _e: self._ajustar_nota())
        self.lbl_nota_sub = tk.Label(lado, text="Clique em EXECUTAR DIAGNÓSTICO.", fg=SUAVE, bg=PAINEL,
                                     font=(FONTE, 9), anchor="w", justify="left", wraplength=170)
        self.lbl_nota_sub.pack(fill="x")
        self.lbl_nota_sub.bind("<Configure>", lambda e, w=self.lbl_nota_sub: w.configure(wraplength=max(e.width - 4, 100)))

        c = Cartao(p, "O que está pesando", EXPLICACAO["problemas"])
        c.grid(row=2, column=1, sticky="nsew", padx=8)
        self.txt_problemas = criar_texto(c.corpo)
        self.txt_problemas.quadro.pack(fill="both", expand=True)
        escrever(self.txt_problemas, [("Aqui aparecem os problemas encontrados.\n", "suave")])

        c = Cartao(p, "Este computador", EXPLICACAO["computador"])
        c.grid(row=2, column=2, sticky="nsew", padx=(8, 0))
        self.txt_pc = criar_texto(c.corpo)
        self.txt_pc.quadro.pack(fill="both", expand=True)
        escrever(self.txt_pc, [("—\n", "suave")])

        self.anel_cpu, self.det_cpu = self._medidor(p, 3, 0, "Processador (CPU)", EXPLICACAO["cpu"], (0, 8))
        self.anel_ram, self.det_ram = self._medidor(p, 3, 1, "Memória (RAM)", EXPLICACAO["ram"], 8)
        self.anel_disco, self.det_disco = self._medidor(p, 3, 2, "Espaço em disco", EXPLICACAO["disco"], (8, 0))
        self.cartoes_resumo = [w for w in p.winfo_children() if isinstance(w, Cartao)]
        self._ajuste_pendente = False
        p.bind("<Configure>", lambda _e: self._agendar_ajuste_resumo())

    def _agendar_ajuste_resumo(self):
        if not self._ajuste_pendente:
            self._ajuste_pendente = True
            self.root.after(60, self._ajustar_resumo)

    def _ajustar_resumo(self):
        """Sem altura para tudo, as explicações curtas dos cartões somem para não cortar os medidores."""
        self._ajuste_pendente = False
        cartoes = [c for c in self.cartoes_resumo if c.winfo_ismapped()]
        if not cartoes:
            return
        visiveis = any(c.exp and c.exp.winfo_ismapped() for c in cartoes)
        falta = any(c.winfo_height() < c.winfo_reqheight() - 2 for c in cartoes)
        if visiveis and falta:
            for c in cartoes:
                c.mostrar_explicacao(False)
        elif not visiveis:
            extra = max((c.exp.winfo_reqheight() + 8 for c in cartoes if c.exp), default=0)
            if all(c.winfo_height() >= c.winfo_reqheight() + extra + 6 for c in cartoes):
                for c in cartoes:
                    c.mostrar_explicacao(True)

    def _criar_boas_vindas(self, pagina):
        """Tela inicial, antes do primeiro diagnóstico (no lugar dos cartões vazios)."""
        f = self.boas_vindas = tk.Frame(pagina, bg=PAINEL, highlightthickness=1, highlightbackground=BORDA)
        f.grid(row=0, column=0, sticky="nsew")
        tk.Frame(f, bg=DESTAQUE, height=3).pack(side="bottom", fill="x")
        miolo = tk.Frame(f, bg=PAINEL)
        # Largura proporcional ao cartão: os textos quebram linha em vez de passar da borda
        miolo.place(relx=0.5, rely=0.47, anchor="center", relwidth=0.84)
        quebrar = []  # (rótulo, recuo) que acompanham a largura

        def ajustar(e):
            for rotulo, recuo in quebrar:
                rotulo.configure(wraplength=max(e.width - recuo, 150))

        miolo.bind("<Configure>", ajustar)
        r = tk.Label(miolo, text="Seu computador está lento?", font=(FONTE, 24, "bold"), fg=TEXTO,
                     bg=PAINEL, justify="left", anchor="w")
        r.pack(anchor="w", fill="x")
        quebrar.append((r, 0))
        r = tk.Label(miolo, text="Este app examina o computador peça por peça e mostra, em linguagem simples, "
                                 "o que está pesando e como resolver. Tudo acontece aqui: nenhum dado sai do computador.",
                     font=(FONTE, 11), fg=SUAVE, bg=PAINEL, justify="left", anchor="w")
        r.pack(anchor="w", fill="x", pady=(6, 22))
        quebrar.append((r, 0))
        passos = [("1", "Clique em EXECUTAR DIAGNÓSTICO", "Leva alguns segundos."),
                  ("2", "Veja a nota e o que está pesando", "Cada problema vem com uma sugestão de como resolver."),
                  ("3", "Salve ou copie o resultado", "Relatório em HTML ou resumo pronto para um chamado de suporte.")]
        for num, titulo, detalhe in passos:
            linha = tk.Frame(miolo, bg=PAINEL)
            linha.pack(anchor="w", pady=5)
            tk.Label(linha, text=num, font=(FONTE, 13, "bold"), fg="white", bg=DESTAQUE, width=2).pack(side="left")
            texto = tk.Frame(linha, bg=PAINEL)
            texto.pack(side="left", padx=12, fill="x", expand=True)
            for txt, fonte, cor in ((titulo, (FONTE, 11, "bold"), TEXTO), (detalhe, (FONTE, 9), SUAVE)):
                r = tk.Label(texto, text=txt, font=fonte, fg=cor, bg=PAINEL, anchor="w", justify="left")
                r.pack(anchor="w")
                quebrar.append((r, 60))
        Botao(miolo, "EXECUTAR DIAGNÓSTICO", self.executar, primario=True).pack(anchor="w", pady=(24, 8))
        ultimo = self.historico[-1] if self.historico else None
        if ultimo:
            r = tk.Label(miolo, text=f"Último diagnóstico neste computador: {historico.formatar_data(ultimo['data'])}"
                                     f" · {ultimo['titulo']} ({ultimo['pontuacao']} de 100)",
                         font=(FONTE, 9), fg=COR.get(ultimo.get("nivel"), SUAVE), bg=PAINEL, anchor="w", justify="left")
            r.pack(anchor="w", fill="x")
            quebrar.append((r, 0))

    def _ajustar_nota(self):
        """Reduz a fonte do título da nota (ex.: ATENÇÃO) até caber no espaço disponível."""
        largura = self.lbl_nota.winfo_width()
        if largura < 20:
            return
        texto = self.lbl_nota.cget("text")
        for tam in (15, 14, 13, 12, 11, 10, 9):
            if tkfont.Font(family=FONTE, size=tam, weight="bold").measure(texto) <= largura - 6:
                break
        if tam != self._tam_nota:
            self._tam_nota = tam
            self.lbl_nota.configure(font=(FONTE, tam, "bold"))

    def _criar_pagina_texto(self, nome):
        p = self._nova_pagina(nome)
        p.columnconfigure(0, weight=1)
        p.rowconfigure(0, weight=1)
        c = Cartao(p, TITULO_CARTAO.get(nome, nome), EXPLICACAO[nome])
        c.grid(row=0, column=0, sticky="nsew")
        disp = {a["id"]: a for a in atalhos.disponiveis()}
        ids = [i for i in ATALHOS_PAGINA.get(nome, []) if i in disp]
        acoes_pagina = {
            "Inicialização": [("Gerenciar programas", self.gerenciar_inicializacao)] if atalhos.SO == "Windows" else [],
            "Processos": [("Encerrar um programa", self.gerenciar_processos)],
            "Rede": [("Limpar cache de DNS", self.limpar_dns)] if atalhos.SO in ("Windows", "Darwin") else [],
        }.get(nome, [])
        if ids or acoes_pagina:
            linha = tk.Frame(c.corpo, bg=PAINEL)
            linha.pack(fill="x", pady=(0, 8))
            for rotulo, cmd in acoes_pagina:
                Botao(linha, rotulo, cmd, primario=True).pack(side="left", padx=(0, 8))
            for i in ids:
                Botao(linha, f"Abrir: {disp[i]['rotulo']}", lambda i=i: self._abrir_atalho(i)).pack(side="left", padx=(0, 8))
        t = criar_texto(c.corpo)
        t.quadro.pack(fill="both", expand=True)
        self.textos[nome] = t
        escrever(t, [(VAZIO[nome] + "\n", "suave")])

    def _criar_monitoramento(self):
        p = self._nova_pagina("Monitoramento")
        p.columnconfigure(0, weight=1)
        p.rowconfigure(2, weight=1)
        c = Cartao(p, "Monitoramento", EXPLICACAO["Monitoramento"])
        c.grid(row=0, column=0, sticky="ew")
        linha = tk.Frame(c.corpo, bg=PAINEL)
        linha.pack(fill="x", pady=(2, 0))
        tk.Label(linha, text="Monitorar por:", fg=TEXTO, bg=PAINEL, font=(FONTE, 10)).pack(side="left")
        self.combo = ttk.Combobox(linha, values=DURACOES, width=14, font=(FONTE, 10))
        self.combo.set("1 minuto")
        self.combo.pack(side="left", padx=10)
        self.btn_monitorar = Botao(linha, "MONITORAR", self.monitorar, primario=True)
        self.btn_monitorar.pack(side="left")
        self.btn_parar = Botao(linha, "Parar", self.parar)
        self.btn_parar.pack(side="left", padx=8)
        self.btn_parar.configure(state="disabled")

        graf = tk.Frame(p, bg=BG)
        graf.grid(row=1, column=0, sticky="ew", pady=8)
        for i in range(3):
            graf.columnconfigure(i, weight=1, uniform="g")
        self.g_cpu = Grafico(graf, "CPU", "%", maximo=100, cor=DESTAQUE)
        self.g_ram = Grafico(graf, "Memória (RAM)", "%", maximo=100, cor="#58a6ff")
        self.g_disco = Grafico(graf, "Disco", " MB/s", cor=COR["ok"])
        for i, g in enumerate((self.g_cpu, self.g_ram, self.g_disco)):
            g.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 6, 0 if i == 2 else 6))

        r = Cartao(p, "Resultado")
        r.grid(row=2, column=0, sticky="nsew")
        self.textos["Monitoramento"] = criar_texto(r.corpo)
        self.textos["Monitoramento"].quadro.pack(fill="both", expand=True)
        escrever(self.textos["Monitoramento"],
                 [("Escolha um tempo e clique em MONITORAR para acompanhar a máquina.\n", "suave")])

    def _criar_limpeza(self):
        p = self._nova_pagina("Limpeza")
        p.columnconfigure(0, weight=1)
        p.rowconfigure(0, weight=1)
        c = Cartao(p, "Limpeza de temporários", EXPLICACAO["Limpeza"])
        c.grid(row=0, column=0, sticky="nsew")
        topo = tk.Frame(c.corpo, bg=PAINEL)
        topo.pack(fill="x", pady=(2, 8))
        self.btn_calc = Botao(topo, "CALCULAR ESPAÇO", self.calcular_limpeza, primario=True)
        self.btn_calc.pack(side="left")
        self.btn_limpar = Botao(topo, "Limpar selecionados", self.limpar_selecionados)
        self.btn_limpar.pack(side="left", padx=10)
        self.btn_limpar.configure(state="disabled")
        self.total_limpeza = tk.Label(topo, text="", fg=TEXTO, bg=PAINEL, font=(FONTE, 10, "bold"))
        self.total_limpeza.pack(side="left", padx=8)
        tk.Label(c.corpo, justify="left", anchor="w", fg=SUAVE, bg=PAINEL, font=(FONTE, 9),
                 text="Só são removidos arquivos com mais de 24 horas, dentro das pastas listadas abaixo.\n"
                      "Nada é apagado sem a sua confirmação. Arquivos em uso são ignorados.").pack(fill="x", pady=(0, 12))
        self.lista_limpeza = tk.Frame(c.corpo, bg=PAINEL)
        self.lista_limpeza.pack(fill="both", expand=True)
        self._lista_vazia("Clique em CALCULAR ESPAÇO para ver quanto dá para liberar.")

    def _criar_ferramentas(self):
        p = self._nova_pagina("Ferramentas")
        p.columnconfigure(0, weight=1)
        p.rowconfigure(0, weight=1)
        c = Cartao(p, "Atalhos do sistema", EXPLICACAO["Ferramentas"])
        c.grid(row=0, column=0, sticky="nsew")
        area = Rolavel(c.corpo)
        area.pack(fill="both", expand=True)
        conteudo = area.interior
        lista = atalhos.disponiveis()
        if not lista:
            tk.Label(conteudo, text="Os atalhos estão disponíveis no Windows e no Mac.", fg=SUAVE, bg=PAINEL,
                     font=(FONTE, 10), anchor="w").pack(fill="x")
        grade = tk.Frame(conteudo, bg=PAINEL)
        grade.pack(fill="x")
        grade.columnconfigure(0, minsize=270)
        grade.columnconfigure(1, weight=1)
        for n, a in enumerate(lista):
            Botao(grade, a["rotulo"], lambda i=a["id"]: self._abrir_atalho(i)).grid(
                row=n, column=0, sticky="ew", pady=4, padx=(0, 16))
            tk.Label(grade, text=a["dica"], fg=SUAVE, bg=PAINEL, font=(FONTE, 9), anchor="w").grid(
                row=n, column=1, sticky="w")
        if atalhos.SO == "Windows":
            tk.Frame(conteudo, bg=BORDA, height=1).pack(fill="x", pady=14)
            adm = atalhos.e_administrador()
            linha = tk.Frame(conteudo, bg=PAINEL)
            linha.pack(fill="x")
            tk.Label(linha, text="Executando como administrador: " + ("sim" if adm else "não"),
                     fg=COR["ok"] if adm else TEXTO, bg=PAINEL, font=(FONTE, 10, "bold"), anchor="w").pack(side="left")
            b = Botao(linha, "REABRIR COMO ADMINISTRADOR", self._reabrir_admin, primario=not adm)
            b.pack(side="right", padx=(0, 4))
            if adm:
                b.configure(state="disabled")
            tk.Label(conteudo, fg=SUAVE, bg=PAINEL, font=(FONTE, 9), anchor="w", justify="left",
                     text="Alguns dados (registro de eventos, tempo de inicialização) só aparecem com permissão de administrador."
                     ).pack(fill="x", pady=(6, 4))

    def _criar_historico(self):
        p = self._nova_pagina("Histórico")
        p.columnconfigure(0, weight=1)
        p.rowconfigure(1, weight=1)
        c = Cartao(p, "Evolução da nota", EXPLICACAO["Histórico"])
        c.grid(row=0, column=0, sticky="ew")
        self.barras = BarrasNota(c.corpo)
        self.barras.pack(fill="x")
        r = Cartao(p, "O que mudou")
        r.grid(row=1, column=0, sticky="nsew", pady=(12, 0))
        self.textos["Histórico"] = criar_texto(r.corpo)
        self.textos["Histórico"].quadro.pack(fill="both", expand=True)
        self._atualizar_historico()

    def _atualizar_historico(self):
        self.barras.definir(self.historico)
        escrever(self.textos["Histórico"], historico.linhas_historico(self.historico))

    # ================= ações com confirmação =================
    def gerenciar_inicializacao(self):
        itens = (self.dados or {}).get("inicializacao")
        if itens is None:
            itens = inicializacao.coletar()

        def linhas():
            out = []
            for it in sorted(itens, key=lambda x: x["nome"].lower()):
                estado = "abre com o Windows" if it.get("ativo", True) else "desativado"
                rotulo = "Desativar" if it.get("ativo", True) else "Reativar"
                out.append((it["nome"], f"{it['origem']} · {estado}", rotulo, lambda it=it: alternar(it)))
            return out

        def alternar(it):
            ativar = not it.get("ativo", True)
            verbo = "reativar" if ativar else "desativar"
            if not messagebox.askyesno("Confirmar", f"{verbo.capitalize()} {it['nome']} na inicialização?\n\n"
                                       "Nada é apagado: dá para reverter aqui ou no Gerenciador de Tarefas.",
                                       parent=janela):
                return
            ok, msg = acoes.alternar_inicializacao(it, ativar)
            janela.mensagem(msg, ok)
            janela.preencher(linhas())
            if ok and self.dados is not None:
                self.dados["inicializacao"] = itens
                self._atualizar()

        janela = JanelaLista(self.root, "Programas da inicialização",
                             "Desativar impede o programa de abrir sozinho quando o Windows inicia. O programa "
                             "continua instalado e você pode abri-lo normalmente.")
        janela.preencher(linhas())

    def gerenciar_processos(self):
        procs = processos.top(12, 0.5)
        lista = {p["pid"]: p for p in procs["por_cpu"] + procs["por_ram"]}.values()

        def linhas():
            out = []
            for p in sorted(lista, key=lambda x: (x["cpu_percent"], x["ram_percent"]), reverse=True):
                info = f"CPU {p['cpu_percent']}% · RAM {p['ram_percent']}% · PID {p['pid']}"
                if acoes.processo_protegido(p["nome"], p["pid"]):
                    out.append((p["nome"], info + " · essencial do sistema", None, None))
                else:
                    out.append((p["nome"], info, "Encerrar", lambda p=p: encerrar(p)))
            return out

        def encerrar(p):
            if not messagebox.askyesno("Confirmar", f"Encerrar {p['nome']}?\n\nO que não estiver salvo nesse "
                                       "programa será perdido.", icon="warning", parent=janela):
                return
            ok, msg = acoes.encerrar_processo(p["pid"], p["nome"])
            janela.mensagem(msg, ok)

        janela = JanelaLista(self.root, "Encerrar um programa",
                             "Os programas que mais usam processador e memória agora. Processos essenciais do "
                             "sistema não podem ser encerrados por aqui.")
        janela.preencher(linhas())

    def limpar_dns(self):
        if not messagebox.askyesno("Limpar cache de DNS",
                                   "O computador esquece os endereços de sites guardados e pergunta de novo. "
                                   "Ajuda quando um site não abre ou abre o endereço errado.\n\nContinuar?"):
            return
        self._rodar(acoes.limpar_cache_dns, "Limpando cache de DNS...",
                    ao_fim=lambda r: (messagebox.showinfo if r[0] else messagebox.showwarning)("Cache de DNS", r[1]))

    def _abrir_atalho(self, id_):
        if not atalhos.abrir(id_):
            messagebox.showwarning("Não foi possível abrir", "Não consegui abrir essa ferramenta neste computador.")

    def _reabrir_admin(self):
        if not messagebox.askyesno("Reabrir como administrador",
                                   "O Windows vai pedir a sua permissão e o app será reaberto.\nContinuar?"):
            return
        if atalhos.reabrir_como_administrador():
            self.root.destroy()
        else:
            messagebox.showwarning("Permissão não concedida", "O app continua aberto sem permissão de administrador.")

    # ================= limpeza =================
    def _lista_vazia(self, texto):
        for w in self.lista_limpeza.winfo_children():
            w.destroy()
        tk.Label(self.lista_limpeza, text=texto, anchor="w", fg=SUAVE, bg=PAINEL, font=(FONTE, 10)).pack(fill="x")

    def _mostrar_limpeza(self, itens):
        self.itens_limpeza = itens
        if self.dados is not None:
            self.dados = dict(self.dados, limpeza=itens)
            self._atualizar()
        for w in self.lista_limpeza.winfo_children():
            w.destroy()
        self.vars_limpeza = {}
        for i in itens:
            linha = tk.Frame(self.lista_limpeza, bg=PAINEL)
            linha.pack(fill="x", pady=4)
            utilizavel = i["acessivel"] and i["bytes"] > 0
            var = tk.BooleanVar(value=utilizavel)
            var.trace_add("write", lambda *_: self._atualizar_total_limpeza())
            self.vars_limpeza[i["id"]] = var
            if i["acessivel"]:
                mais = "+" if i["incompleto"] else ""
                rotulo = f"{i['nome']} — {limpeza.formatar_tamanho(i['bytes'])}{mais} ({i['arquivos']} arquivos)"
            else:
                rotulo = f"{i['nome']} — pasta não encontrada ou sem acesso"
            tk.Checkbutton(linha, text=rotulo, variable=var, anchor="w", bg=PAINEL, fg=TEXTO,
                           selectcolor=PAINEL2, activebackground=PAINEL, activeforeground=TEXTO,
                           disabledforeground=SUAVE, highlightthickness=0, bd=0, font=(FONTE, 10, "bold"),
                           state="normal" if utilizavel else "disabled").pack(fill="x")
            detalhe = tk.Label(linha, text=f"{i['explicacao']}  Pasta: {i['pasta']}", anchor="w", justify="left",
                               fg=SUAVE, bg=PAINEL, font=(FONTE, 8))
            detalhe.pack(fill="x", padx=26)
            detalhe.bind("<Configure>", lambda e, w=detalhe: w.configure(wraplength=max(e.width - 4, 200)))
        self._atualizar_total_limpeza()

    def _selecionados(self):
        return [i for i in (self.itens_limpeza or [])
                if self.vars_limpeza.get(i["id"]) and self.vars_limpeza[i["id"]].get()]

    def _atualizar_total_limpeza(self):
        sel = self._selecionados()
        total = sum(i["bytes"] for i in sel)
        self.total_limpeza.configure(text=f"Selecionado: {limpeza.formatar_tamanho(total)}" if sel else "Nada selecionado")
        self.btn_limpar.configure(state="normal" if sel else "disabled")

    # ================= atualização da tela =================
    def _atualizar(self):
        d = self.dados
        achados = analise.analisar(d)
        self.boas_vindas.grid_remove()
        self.painel_resumo.grid()
        self._atualizar_alertas(achados)
        nota = analise.resumo_nota(achados)
        cor = COR[nota["nivel"]]
        self.anel_nota.definir(nota["pontuacao"], str(nota["pontuacao"]), "de 100", cor)
        self.lbl_nota.configure(text=nota["titulo"], fg=cor)
        self.root.update_idletasks()
        self._ajustar_nota()
        sub = apresentacao.descrever_nota(nota)
        comp = historico.comparar(*self.historico[-2:]) if len(self.historico) >= 2 else None
        if comp and self.historico[-1].get("pontuacao") == nota["pontuacao"]:
            if comp["delta"]:
                sinal = "+" if comp["delta"] > 0 else ""
                sub += f"\n{sinal}{comp['delta']} desde {historico.formatar_data(comp['desde'])[:5]}"
            else:
                sub += f"\nIgual a {historico.formatar_data(comp['desde'])[:5]}"
        self.lbl_nota_sub.configure(text=sub)

        linhas = []
        for a in achados:
            if a["nivel"] == "ok":
                continue
            linhas += [(f"● {a['titulo']}\n", a["nivel"]), (f"{a['detalhe']}\n", "")]
            if a["sugestao"]:
                linhas.append((f"→ {a['sugestao']}\n", "suave"))
            linhas.append(("\n", ""))
        escrever(self.txt_problemas, linhas or [("Nenhum problema encontrado.\n", "ok")])

        s, c, m = d["sistema"], d["cpu"], d["memoria"]
        escrever(self.txt_pc, [
            (f"{s['host']}\n", "titulo"),
            (f"{s['so']} {s['versao_so']} ({s['arquitetura']})\n", ""),
            ("Processador\n", "suave"),
            (f"{c['modelo']}\n{c['nucleos_fisicos']} núcleos / {c['nucleos_logicos']} threads\n", ""),
            ("Memória · tempo ligado\n", "suave"),
            (f"{m['ram_total_gb']} GB · {s['uptime_horas']} h\n", ""),
        ])

        cpu = c["uso_percent"]
        self.anel_cpu.definir(cpu, f"{cpu:.0f}%", "em uso", cor_por_uso(cpu))
        freq = f"\n{c['freq_atual_mhz']} MHz" if c.get("freq_atual_mhz") else ""
        self.det_cpu.configure(fg=TEXTO, text=f"{nome_curto_cpu(c['modelo'])}\n{c['nucleos_fisicos']} núcleos / {c['nucleos_logicos']} threads{freq}")
        ram = m["ram_uso_percent"]
        self.anel_ram.definir(ram, f"{ram:.0f}%", "em uso", cor_por_uso(ram, 80, 90))
        self.det_ram.configure(fg=TEXTO, text=f"{m['ram_usada_gb']} de {m['ram_total_gb']} GB usados\n{m['ram_livre_gb']} GB livres")
        if d["disco"]:
            pt = d["disco"][0]
            self.anel_disco.definir(pt["uso_percent"], f"{pt['uso_percent']:.0f}%", "usado", cor_por_uso(pt["uso_percent"], 85, 95))
            self.det_disco.configure(fg=TEXTO, text=f"{pt['ponto']}\n{pt['livre_gb']} GB livres de {pt['total_gb']} GB")

        conteudo = apresentacao.abas(d)
        conteudo["Relatório"] = apresentacao.montar_linhas(d)
        for nome, t in self.textos.items():
            if nome == "Histórico":
                continue  # atualizado por _atualizar_historico
            if nome == "Monitoramento":
                linhas_m = conteudo.get(nome)
                if linhas_m:
                    escrever(t, linhas_m)
            else:
                escrever(t, conteudo.get(nome) or [(VAZIO[nome] + "\n", "suave")])

    def _ocupado(self, ocupado, pode_parar=False):
        estado = "disabled" if ocupado else "normal"
        for b in (self.btn_rodar, self.btn_monitorar, self.btn_calc):
            b.configure(state=estado)
        self.combo.configure(state="disabled" if ocupado else "normal")
        self.btn_parar.configure(state="normal" if (ocupado and pode_parar) else "disabled")
        self.btn_salvar.configure(state="disabled" if (ocupado or not self.dados) else "normal")
        self.btn_copiar.configure(state="disabled" if (ocupado or not self.dados) else "normal")
        if ocupado:
            self.btn_limpar.configure(state="disabled")
        elif self.itens_limpeza:
            self._atualizar_total_limpeza()

    # ================= execução em segundo plano =================
    def _rodar(self, alvo, status, pode_parar=False, aba_final="Resumo", ao_fim=None):
        self.ao_fim = ao_fim
        self._ocupado(True, pode_parar)
        self.barra.configure(value=0)
        self.status.configure(text=status)
        self.aba_final = aba_final
        threading.Thread(target=self._thread, args=(alvo,), daemon=True).start()
        self.root.after(100, self._checar)

    def _thread(self, alvo):
        try:
            self.fila.put(("fim", alvo()))
        except Exception as e:  # mostra o erro na tela em vez de travar
            self.fila.put(("erro", str(e)))

    def _checar(self):
        try:
            while True:
                msg = self.fila.get_nowait()
                if msg[0] == "prog":
                    self.barra.configure(maximum=msg[2], value=msg[1])
                    self.status.configure(text=f"Monitorando... {msg[1]}/{msg[2]} s")
                elif msg[0] == "amostra":
                    self.g_cpu.adicionar(msg[1])
                    self.g_ram.adicionar(msg[2])
                    self.g_disco.adicionar(msg[3])
                elif msg[0] == "status":
                    self.status.configure(text=msg[1])
                else:
                    self._concluir(msg)
                    return
        except queue.Empty:
            self.root.after(100, self._checar)

    def _concluir(self, msg):
        self._ocupado(False)
        if msg[0] == "erro":
            self.registrar_historico = False
            self.status.configure(text="Erro.")
            messagebox.showerror("Erro", msg[1])
            return
        if self.ao_fim:
            self.status.configure(text="Concluído.")
            self.ao_fim(msg[1])
            return
        self.dados = msg[1]
        if self.registrar_historico:
            self.registrar_historico = False
            achados = analise.analisar(self.dados)
            registro = historico.registrar(self.dados, achados, analise.resumo_nota(achados))
            if registro:
                self.historico.append(registro)
                self._atualizar_historico()
        self._atualizar()
        self.mostrar_pagina(self.aba_final)
        self.btn_salvar.configure(state="normal")
        self.btn_copiar.configure(state="normal")
        self.barra.configure(value=self.barra["maximum"])
        self.status.configure(text="Concluído.")

    # ================= ações =================
    def executar(self):
        itens = self.itens_limpeza

        def alvo():
            d = coletar_tudo()
            if itens:
                d["limpeza"] = itens
            return d

        self.registrar_historico = True
        self._rodar(alvo, "Coletando dados e testando a rede (alguns segundos)...")

    def monitorar(self):
        try:
            segundos = monitor.parse_duracao(self.combo.get())
        except ValueError as e:
            messagebox.showwarning("Tempo inválido", f"{e}.\nExemplos: 30 segundos, 2 minutos, 90.")
            return
        self.parar_ev = threading.Event()
        base = self.dados
        for g in (self.g_cpu, self.g_ram, self.g_disco):
            g.reiniciar(segundos)
        self.mostrar_pagina("Monitoramento")

        def alvo():
            dados = dict(base) if base else coletar_tudo()
            self.fila.put(("status", f"Monitorando por {monitor.formatar_duracao(segundos)}..."))
            resultado = monitor.monitorar(
                segundos, ao_progresso=lambda a, b: self.fila.put(("prog", a, b)), parar=self.parar_ev,
                ao_amostra=lambda c, r, dk: self.fila.put(("amostra", c, r, dk)))
            if resultado:
                dados["monitor"] = resultado
            return dados

        self._rodar(alvo, "Preparando...", pode_parar=True, aba_final="Monitoramento")

    def parar(self):
        self.parar_ev.set()
        self.btn_parar.configure(state="disabled")
        self.status.configure(text="Encerrando e analisando o que foi coletado...")

    def calcular_limpeza(self):
        self.mostrar_pagina("Limpeza")
        self._rodar(limpeza.estimar, "Calculando arquivos temporários...", ao_fim=self._mostrar_limpeza)

    def limpar_selecionados(self):
        sel = self._selecionados()
        if not sel:
            return
        total = limpeza.formatar_tamanho(sum(i["bytes"] for i in sel))
        nomes = "\n".join(f" • {i['nome']}" for i in sel)
        if not messagebox.askyesno(
                "Confirmar limpeza",
                f"Apagar cerca de {total} de arquivos temporários?\n\n{nomes}\n\n"
                "Só arquivos com mais de 24 horas serão removidos. Isso não pode ser desfeito."):
            return
        ids = [i["id"] for i in sel]
        self._rodar(lambda: limpeza.limpar(ids), "Limpando...", ao_fim=self._fim_limpeza)

    def _fim_limpeza(self, r):
        messagebox.showinfo(
            "Limpeza concluída",
            f"Liberado: {limpeza.formatar_tamanho(r['liberado_bytes'])} ({r['removidos']} arquivos).\n"
            f"{r['falhas']} arquivo(s) em uso ou sem permissão foram ignorados.")
        self.calcular_limpeza()

    def copiar_chamado(self):
        """Copia um resumo curto (computador, nota e problemas) para colar em um chamado."""
        if not self.dados:
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(relatorio.resumo_chamado(self.dados))
        self.root.update()  # mantém o texto na área de transferência mesmo se a janela fechar
        self.status.configure(text="Resumo copiado. Cole no chamado com Ctrl+V (no Mac, Cmd+V).")

    def salvar(self):
        if not self.dados:
            return
        nome = f"diagnostico_{self.dados['sistema']['host']}_{datetime.now():%Y%m%d_%H%M}"
        caminho = filedialog.asksaveasfilename(
            defaultextension=".html", filetypes=[("Página HTML (com cores)", "*.html"), ("Texto", "*.txt")],
            initialfile=f"{nome}.html", title="Salvar relatório")
        if not caminho:
            return
        try:
            relatorio.salvar_arquivo(self.dados, caminho)
        except OSError as e:
            messagebox.showerror("Não foi possível salvar", str(e))
            return
        self.status.configure(text=f"Salvo em {caminho}")
        if caminho.lower().endswith((".html", ".htm")) and messagebox.askyesno(
                "Relatório salvo", "Relatório salvo. Abrir no navegador agora?"):
            webbrowser.open(Path(caminho).as_uri())


def nome_curto_cpu(nome):
    """'13th Gen Intel(R) Core(TM) i5-13420H' -> 'Intel Core i5-13420H' (cabe no cartão)."""
    nome = re.sub(r"\((R|TM|tm|r)\)|\bCPU\b|@.*$|\b\d+(st|nd|rd|th) Gen\b|Processor|\d+-Core", "", nome or "")
    return " ".join(nome.split()) or "Processador"


def aplicar_icone(root):
    """Ícone na barra de título e na barra de tarefas (Windows) ou no Dock (Mac).

    Passa um desenho para cada tamanho: o sistema escolhe o mais próximo em vez de encolher um só (borrado)."""
    pasta = Path(__file__).parent / "recursos"
    try:
        if platform.system() == "Windows":
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Diagnostico.App")
            root.iconbitmap(default=str(pasta / "icone.ico"))
        imagens = [tk.PhotoImage(file=str(pasta / f"icone-{t}.png")) for t in (256, 128, 64, 48, 32, 24, 16)
                   if (pasta / f"icone-{t}.png").exists()]
        if imagens:
            root._icones = imagens  # mantém as imagens vivas enquanto a janela existir
            root.iconphoto(True, *imagens)
    except (tk.TclError, OSError, AttributeError):
        pass  # sem ícone o app funciona do mesmo jeito


def ativar_nitidez():
    """Windows: avisa que o app sabe lidar com a escala da tela (125%, 150%...).

    Sem isso o Windows desenha a janela em 100% e amplia como uma foto, o que deixa textos e ícone embaçados.
    Precisa ser chamado antes de criar a janela."""
    if platform.system() != "Windows":
        return
    import ctypes
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)  # Windows 8.1 ou mais novo
    except (AttributeError, OSError):
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except (AttributeError, OSError):
            pass


def escala_da_tela(root):
    """1.0 em 100%, 1.25 em 125%... (no Mac o sistema já cuida disso e o valor fica em 1)."""
    try:
        return max(1.0, root.winfo_fpixels("1i") / 96)
    except tk.TclError:
        return 1.0


def main():
    ativar_nitidez()
    root = tk.Tk()
    aplicar_icone(root)
    App(root)
    root.mainloop()
