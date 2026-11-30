"""Tema escuro com destaque laranja e componentes visuais da janela (tkinter puro)."""
import platform
import tkinter as tk
from tkinter import ttk

_SO = platform.system()
FONTE = "Segoe UI" if _SO == "Windows" else "Helvetica Neue" if _SO == "Darwin" else "DejaVu Sans"
MONO = "Consolas" if _SO == "Windows" else "Menlo" if _SO == "Darwin" else "DejaVu Sans Mono"

BG = "#141518"        # fundo da janela
MENU = "#101113"      # menu lateral
PAINEL = "#1e2024"    # cartões
PAINEL2 = "#2a2d33"   # campos e botões
BORDA = "#33363c"
TEXTO = "#e8e9eb"
SUAVE = "#8b9098"
TRILHO = "#2f3238"
DESTAQUE = "#ff5a1f"  # laranja
DESTAQUE_HOVER = "#ff7a45"
COR = {"ok": "#3fb950", "atencao": "#e3b341", "falha": "#f85149", "neutro": "#6e7681"}


def fonte_icones(root):
    """Nome da fonte de ícones do sistema, se existir (Windows 10/11: Segoe Fluent Icons ou MDL2 Assets)."""
    from tkinter import font as tkfont
    familias = set(tkfont.families(root))
    for nome in ("Segoe Fluent Icons", "Segoe MDL2 Assets"):
        if nome in familias:
            return nome
    return None


def cor_por_uso(percent, limite_atencao=70, limite_falha=90):
    if percent >= limite_falha:
        return COR["falha"]
    if percent >= limite_atencao:
        return COR["atencao"]
    return COR["ok"]


def aplicar_estilo(root):
    """Deixa Combobox, barra de progresso e rolagem no tema escuro (tema 'clam' funciona igual em todo SO)."""
    s = ttk.Style(root)
    s.theme_use("clam")
    s.configure("TCombobox", fieldbackground=PAINEL2, background=PAINEL2, foreground=TEXTO,
                arrowcolor=TEXTO, bordercolor=BORDA, lightcolor=PAINEL2, darkcolor=PAINEL2,
                selectbackground=PAINEL2, selectforeground=TEXTO, padding=5)
    s.map("TCombobox", fieldbackground=[("readonly", PAINEL2), ("disabled", PAINEL)],
          foreground=[("disabled", SUAVE)], selectbackground=[("readonly", PAINEL2)],
          selectforeground=[("readonly", TEXTO)])
    root.option_add("*TCombobox*Listbox.background", PAINEL2)
    root.option_add("*TCombobox*Listbox.foreground", TEXTO)
    root.option_add("*TCombobox*Listbox.selectBackground", DESTAQUE)
    root.option_add("*TCombobox*Listbox.selectForeground", "white")
    s.configure("Horizontal.TProgressbar", troughcolor=PAINEL2, background=DESTAQUE,
                bordercolor=PAINEL2, lightcolor=DESTAQUE, darkcolor=DESTAQUE, thickness=8)
    s.configure("Vertical.TScrollbar", troughcolor=PAINEL, background=PAINEL2, bordercolor=PAINEL,
                arrowcolor=SUAVE, lightcolor=PAINEL2, darkcolor=PAINEL2)
    s.map("Vertical.TScrollbar", background=[("active", BORDA)])


class Botao(tk.Label):
    """Botão feito com Label para ter as mesmas cores em Windows, Mac e Linux."""

    def __init__(self, master, texto, comando, primario=False):
        self._cmd, self._primario, self._estado = comando, primario, "normal"
        super().__init__(master, text=texto, font=(FONTE, 10, "bold"), padx=16, pady=8, bd=0,
                         cursor="hand2", highlightthickness=1)
        self._pintar(False)
        self.bind("<Enter>", lambda _e: self._pintar(True))
        self.bind("<Leave>", lambda _e: self._pintar(False))
        self.bind("<Button-1>", self._clicar)

    def _pintar(self, hover):
        if self._estado == "disabled":
            cores = dict(bg=PAINEL, fg="#5c616a", highlightbackground=BORDA, cursor="arrow")
        elif self._primario:
            cores = dict(bg=DESTAQUE_HOVER if hover else DESTAQUE, fg="white",
                         highlightbackground=DESTAQUE, cursor="hand2")
        else:
            cores = dict(bg=BORDA if hover else PAINEL2, fg=TEXTO,
                         highlightbackground=BORDA, cursor="hand2")
        super().configure(**cores)

    def _clicar(self, _e):
        if self._estado == "normal" and self._cmd:
            self._cmd()

    def configure(self, cnf=None, **kw):
        if "state" in kw:
            self._estado = kw.pop("state")
            self._pintar(False)
        if cnf or kw:
            super().configure(cnf, **kw)

    config = configure


class Cartao(tk.Frame):
    """Painel com título, explicação curta e barra laranja embaixo (como na referência)."""

    def __init__(self, master, titulo, explicacao=None):
        super().__init__(master, bg=PAINEL, highlightthickness=1, highlightbackground=BORDA,
                         highlightcolor=BORDA)
        tk.Frame(self, bg=DESTAQUE, height=3).pack(side="bottom", fill="x")
        tk.Label(self, text=titulo.upper(), font=(FONTE, 10, "bold"), fg=TEXTO, bg=PAINEL,
                 anchor="w").pack(fill="x", padx=16, pady=(14, 2))
        self.exp = None
        if explicacao:
            exp = self.exp = tk.Label(self, text=explicacao, font=(FONTE, 9), fg=SUAVE, bg=PAINEL,
                                      anchor="w", justify="left")
            exp.pack(fill="x", padx=16, pady=(0, 8))
            exp.bind("<Configure>", lambda e, w=exp: w.configure(wraplength=max(e.width - 4, 120)))
        self.corpo = tk.Frame(self, bg=PAINEL)
        self.corpo.pack(fill="both", expand=True, padx=16, pady=(0, 10))

    def mostrar_explicacao(self, mostrar):
        """Esconde a explicação curta quando falta altura (janela pequena ou fonte grande)."""
        if not self.exp or mostrar == self.exp.winfo_ismapped():
            return
        if mostrar:
            self.exp.pack(fill="x", padx=16, pady=(0, 8), before=self.corpo)
        else:
            self.exp.pack_forget()


class Anel(tk.Canvas):
    """Medidor circular (0 a 100) com valor no centro."""

    def __init__(self, master, tamanho=130, espessura=11):
        super().__init__(master, width=tamanho, height=tamanho, bg=PAINEL, highlightthickness=0)
        self.tamanho, self.espessura = tamanho, espessura
        self.valor, self.centro, self.sub, self.cor = None, "—", "", COR["neutro"]
        self.desenhar()

    def definir(self, valor, centro, sub="", cor=DESTAQUE):
        self.valor, self.centro, self.sub, self.cor = valor, centro, sub, cor
        self.desenhar()

    def desenhar(self):
        self.delete("all")
        t, e = self.tamanho, self.espessura
        m = e / 2 + 3
        caixa = (m, m, t - m, t - m)
        self.create_oval(*caixa, outline=TRILHO, width=e)
        if self.valor is not None and self.valor > 0:
            self.create_arc(*caixa, start=90, extent=-min(self.valor, 100) / 100 * 359.9,
                            style="arc", outline=self.cor, width=e)
        self.create_text(t / 2, t / 2 - (7 if self.sub else 0), text=self.centro, fill=TEXTO,
                         font=(FONTE, int(t / 5.2), "bold"))
        if self.sub:
            self.create_text(t / 2, t / 2 + t / 6, text=self.sub, fill=SUAVE, font=(FONTE, 8))


class Grafico(tk.Canvas):
    """Gráfico de linha simples, desenhado conforme os valores chegam."""

    def __init__(self, master, titulo, unidade="%", maximo=None, cor=DESTAQUE, altura=150):
        super().__init__(master, height=altura, bg=PAINEL, highlightthickness=1,
                         highlightbackground=BORDA)
        self.titulo, self.unidade, self.maximo_fixo, self.cor = titulo, unidade, maximo, cor
        self.valores, self.total = [], None
        self.bind("<Configure>", lambda _e: self.desenhar())
        self.after(50, self.desenhar)

    def reiniciar(self, total=None):
        self.valores, self.total = [], total
        self.desenhar()

    def adicionar(self, valor):
        self.valores.append(valor)
        self.desenhar()

    def desenhar(self):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 80 or h < 60:
            return
        esq, dir_, topo, base = 42, 12, 30, h - 14
        maximo = self.maximo_fixo or max(10.0, max(self.valores, default=0) * 1.25)
        atual = f"{self.valores[-1]:.0f}{self.unidade}" if self.valores else "—"
        self.create_text(12, 14, anchor="w", text=self.titulo.upper(), font=(FONTE, 9, "bold"), fill=TEXTO)
        self.create_text(w - 12, 14, anchor="e", text=atual, font=(FONTE, 10, "bold"), fill=self.cor)
        for frac in (0, 0.5, 1):
            y = base - frac * (base - topo)
            self.create_line(esq, y, w - dir_, y, fill=TRILHO, dash=(2, 4) if frac else ())
            self.create_text(esq - 5, y, anchor="e", text=f"{maximo * frac:.0f}",
                             font=(FONTE, 7), fill=SUAVE)
        n = len(self.valores)
        if n == 0:
            return
        passos = max((self.total or n) - 1, 1)
        pontos = []
        for i, v in enumerate(self.valores):
            pontos += [esq + (w - esq - dir_) * min(i / passos, 1),
                       base - (base - topo) * min(v / maximo, 1)]
        if n == 1:
            x, y = pontos
            self.create_oval(x - 3, y - 3, x + 3, y + 3, fill=self.cor, outline=self.cor)
        else:
            self.create_line(*pontos, fill=self.cor, width=2)


class BarrasNota(tk.Canvas):
    """Barras com a nota de cada diagnóstico (mais antigo à esquerda), coloridas pelo nível."""

    def __init__(self, master, altura=170):
        super().__init__(master, height=altura, bg=PAINEL, highlightthickness=0)
        self.registros = []
        self.bind("<Configure>", lambda _e: self.desenhar())

    def definir(self, registros):
        self.registros = list(registros)[-20:]
        self.desenhar()

    def desenhar(self):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 80 or h < 60:
            return
        esq, dir_, topo, base = 34, 8, 18, h - 22
        for valor in (0, 60, 90, 100):
            y = base - (base - topo) * valor / 100
            self.create_line(esq, y, w - dir_, y, fill=TRILHO, dash=() if valor in (0, 100) else (2, 4))
            if valor != 100:  # o 100 fica colado no 90; a linha de cima já marca o máximo
                self.create_text(esq - 6, y, anchor="e", text=str(valor), font=(FONTE, 7), fill=SUAVE)
        if not self.registros:
            self.create_text(w / 2, (topo + base) / 2, text="Sem diagnósticos salvos ainda",
                             font=(FONTE, 10), fill=SUAVE)
            return
        n = len(self.registros)
        largura = (w - esq - dir_) / max(n, 6)
        for i, r in enumerate(self.registros):
            x0 = esq + i * largura + largura * 0.2
            x1 = x0 + largura * 0.6
            y = base - (base - topo) * max(r["pontuacao"], 2) / 100
            self.create_rectangle(x0, y, x1, base, fill=COR.get(r.get("nivel"), COR["neutro"]), outline="")
            self.create_text((x0 + x1) / 2, y - 7, text=str(r["pontuacao"]), font=(FONTE, 8, "bold"), fill=TEXTO)
            data = str(r.get("data", ""))
            rotulo = f"{data[8:10]}/{data[5:7]}" if len(data) >= 10 else ""
            self.create_text((x0 + x1) / 2, base + 11, text=rotulo, font=(FONTE, 7), fill=SUAVE)


def criar_texto(master, altura=None):
    """Área de texto somente leitura, no tema escuro, com rolagem e as cores de status."""
    quadro = tk.Frame(master, bg=PAINEL)
    barra = ttk.Scrollbar(quadro, orient="vertical")
    txt = tk.Text(quadro, bg=PAINEL, fg="#d3d6db", font=(MONO, 10), bd=0, highlightthickness=0,
                  wrap="word", state="disabled", cursor="arrow", padx=2, pady=2,
                  selectbackground="#3a3f47", yscrollcommand=barra.set, spacing1=1)
    if altura:
        txt.configure(height=altura)
    barra.configure(command=txt.yview)
    barra.pack(side="right", fill="y")
    txt.pack(side="left", fill="both", expand=True)
    txt.tag_configure("titulo", font=(MONO, 10, "bold"), foreground=DESTAQUE)
    txt.tag_configure("suave", foreground=SUAVE)
    for nivel in ("ok", "atencao", "falha"):
        txt.tag_configure(nivel, foreground=COR[nivel], font=(MONO, 10, "bold"))
    txt.quadro = quadro
    return txt


def escrever(txt, linhas):
    txt.configure(state="normal")
    txt.delete("1.0", "end")
    for t, tag in linhas:
        txt.insert("end", t, tag or ())
    txt.configure(state="disabled")


class Rolavel(tk.Frame):
    """Área com rolagem vertical (barra e roda do mouse) para conteúdo maior que a janela."""

    def __init__(self, master, bg=PAINEL):
        super().__init__(master, bg=bg)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self._barra = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self._barra.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.interior = tk.Frame(self.canvas, bg=bg)
        self._janela = self.canvas.create_window((0, 0), window=self.interior, anchor="nw")
        self.interior.bind("<Configure>", lambda _e: self._reajustar())
        self.canvas.bind("<Configure>", self._ao_redimensionar)
        for w in (self.canvas, self.interior):
            w.bind("<Enter>", self._ligar_roda)
            w.bind("<Leave>", self._desligar_roda)

    def _ao_redimensionar(self, e):
        self.canvas.itemconfigure(self._janela, width=e.width)
        self._reajustar()

    def _reajustar(self):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        precisa = self.interior.winfo_reqheight() > self.canvas.winfo_height() > 1
        if precisa and not self._barra.winfo_ismapped():
            self._barra.pack(side="right", fill="y")
        elif not precisa and self._barra.winfo_ismapped():
            self._barra.pack_forget()
            self.canvas.yview_moveto(0)

    def _ligar_roda(self, _e):
        self.canvas.bind_all("<MouseWheel>", self._roda)
        self.canvas.bind_all("<Button-4>", self._roda)
        self.canvas.bind_all("<Button-5>", self._roda)

    def _desligar_roda(self, _e):
        for ev in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.canvas.unbind_all(ev)

    def _roda(self, e):
        if not self._barra.winfo_ismapped():
            return
        if e.num == 4:
            passo = -1
        elif e.num == 5:
            passo = 1
        else:
            passo = -1 if e.delta > 0 else 1
        self.canvas.yview_scroll(passo, "units")
