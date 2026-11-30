"""Monta o texto do diagnóstico como lista de (texto, tag).

A mesma saída é usada pelo terminal, pela janela e pelo relatório .txt.
Tags: "titulo", "ok", "atencao", "falha" ou "" (texto normal).
"""
from . import analise
from .coletores.limpeza import formatar_tamanho

ROTULOS = {"ok": "[ OK ]", "atencao": "[ !! ]", "falha": "[FALHA]"}


def secao_inventario(d):
    s, c, m = d["sistema"], d["cpu"], d["memoria"]
    out = [
        ("INVENTÁRIO\n", "titulo"),
        (f" Host ....... {s['host']}\n", ""),
        (f" Sistema .... {s['so']} {s['versao_so']} ({s['arquitetura']})\n", ""),
        (f" Uptime ..... {s['uptime_horas']} h\n", ""),
        (f" CPU ........ {c['modelo']} ({c['nucleos_fisicos']}N/{c['nucleos_logicos']}T)\n", ""),
        (f" RAM ........ {m['ram_total_gb']} GB (swap {m['swap_total_gb']} GB)\n", ""),
    ]
    for f in d.get("discos_fisicos", []):
        tam = f" {f['tamanho_gb']} GB," if f["tamanho_gb"] else ""
        out.append((f" Disco ...... {f['nome']} [{f['tipo']}]{tam} saúde: {f['saude']}\n", ""))
    for p in d["disco"]:
        out.append((f" Partição ... {p['ponto']} [{p['fs']}] {p['total_gb']} GB, {p['livre_gb']} GB livres\n", ""))
    return out


def descrever_nota(nota):
    partes = []
    if nota["falhas"]:
        partes.append(f"{nota['falhas']} falha(s)")
    if nota["atencoes"]:
        partes.append(f"{nota['atencoes']} alerta(s)")
    partes.append(f"{nota['oks']} ok")
    return ", ".join(partes)


def secao_diagnostico(d):
    achados = analise.analisar(d)
    nota = analise.resumo_nota(achados)
    out = [("\nDIAGNÓSTICO DE LENTIDÃO\n", "titulo"),
           (f" NOTA GERAL: {nota['titulo']}  ({descrever_nota(nota)})\n\n", nota["nivel"])]
    for a in achados:
        out.append((f" {ROTULOS[a['nivel']]} {a['titulo']}\n", a["nivel"]))
        out.append((f"          {a['detalhe']}\n", ""))
        if a["sugestao"] and a["nivel"] != "ok":
            out.append((f"          -> {a['sugestao']}\n", ""))
    return out


def secao_discos(d):
    out = [("DISCOS FÍSICOS\n", "titulo")]
    fisicos = d.get("discos_fisicos", [])
    if not fisicos:
        out.append(("   Não foi possível identificar os discos físicos neste sistema.\n", ""))
    for f in fisicos:
        tam = f" {f['tamanho_gb']} GB," if f["tamanho_gb"] else ""
        out.append((f"   {f['nome']} [{f['tipo']}]{tam} saúde: {f['saude']}\n", ""))
    out.append(("\nPARTIÇÕES\n", "titulo"))
    for p in d["disco"]:
        out.append((f"   {p['ponto']} [{p['fs']}] {p['total_gb']} GB, {p['livre_gb']} GB livres ({p['uso_percent']}% usado)\n", ""))
    return out


def secao_inicializacao(d):
    itens = d.get("inicializacao")
    if itens is None:
        return []
    ativos = sum(1 for i in itens if i.get("ativo", True))
    out = [(f"\nPROGRAMAS NA INICIALIZAÇÃO ({ativos} ativos de {len(itens)})\n", "titulo")]
    if not itens:
        out.append(("   Nenhum item encontrado.\n", ""))
    for it in sorted(itens, key=lambda x: (not x.get("ativo", True), x["nome"].lower())):
        if it.get("ativo", True):
            out.append((f"   {it['nome'][:34]:<34} {it['origem']}\n", ""))
        else:
            out.append((f"   {it['nome'][:34]:<34} {it['origem']} (desativado)\n", "suave"))
    return out


def secao_bateria(d):
    b = d.get("bateria")
    if b is None:
        return []
    out = [("\nBATERIA\n", "titulo")]
    if not b.get("presente"):
        out.append(("   Nenhuma bateria detectada (computador de mesa).\n", ""))
        return out
    out.append((f" Carga atual ..... {b['percent']}% ({'na tomada' if b['na_tomada'] else 'na bateria'})\n", ""))
    if b.get("saude_pct") is not None:
        out.append((f" Saúde ........... {b['saude_pct']}% da capacidade original\n", ""))
    if b.get("capacidade_projeto_mwh") and b.get("capacidade_atual_mwh"):
        out.append((f" Capacidade ...... {b['capacidade_atual_mwh']} de {b['capacidade_projeto_mwh']} mWh\n", ""))
    if b.get("ciclos"):
        out.append((f" Ciclos de carga . {b['ciclos']}\n", ""))
    if b.get("condicao"):
        out.append((f" Condição ........ {b['condicao']}\n", ""))
    return out


def secao_rede(d):
    r = d.get("rede")
    if not r:
        return []
    out = [("\nREDE\n", "titulo"),
           (f" Internet ....... {'acessível' if r['internet'] else 'sem resposta'}\n", "")]
    for a in r["alvos"]:
        if a["medio_ms"] is None:
            out.append((f" {a['nome']:<14}... sem resposta ({a['falhas']}/{a['tentativas']} falhas)\n", ""))
        else:
            out.append((f" {a['nome']:<14}... média {a['medio_ms']} ms, pico {a['max_ms']} ms, "
                        f"{a['falhas']}/{a['tentativas']} falhas\n", ""))
    dns = r["dns"]
    if dns["medio_ms"] is None:
        out.append((" DNS ........... sem resposta\n", ""))
    else:
        pico = f", pico {dns['max_ms']} ms" if dns.get("max_ms") is not None else ""
        out.append((f" DNS ........... média {dns['medio_ms']} ms{pico} ({dns['falhas']} falha(s))\n", ""))
    for ad in r["adaptadores"]:
        vel = f" ({ad['velocidade_mbps']} Mb/s)" if ad["velocidade_mbps"] else ""
        out.append((f" Adaptador ..... {ad['nome']}{vel}\n", ""))
    return out


def secao_limpeza(d):
    itens = d.get("limpeza")
    if not itens:
        return []
    out = [("\nARQUIVOS TEMPORÁRIOS (estimativa)\n", "titulo")]
    for i in itens:
        if not i["acessivel"]:
            out.append((f"   {i['nome']:<30} pasta não encontrada ou sem acesso\n", ""))
        else:
            mais = "+" if i["incompleto"] else ""
            out.append((f"   {i['nome']:<30} {formatar_tamanho(i['bytes'])}{mais} ({i['arquivos']} arquivos)\n", ""))
    out.append((f"   Total removível: {formatar_tamanho(sum(i['bytes'] for i in itens))}\n", "titulo"))
    return out


def secao_atualizacoes(d):
    if "atualizacoes" not in d:
        return []
    a = d["atualizacoes"]
    out = [("\nATUALIZAÇÕES\n", "titulo")]
    if not a:
        out.append(("   Não foi possível verificar neste sistema.\n", ""))
        return out
    if a.get("reboot_pendente") is not None:
        out.append((f" Reinício pendente ... {'sim' if a['reboot_pendente'] else 'não'}\n", ""))
    if a.get("pendentes") is not None:
        out.append((f" Pendentes ........... {len(a['pendentes'])}\n", ""))
        for t in a["pendentes"][:8]:
            out.append((f"   - {t[:90]}\n", ""))
        if len(a["pendentes"]) > 8:
            out.append((f"   ... e mais {len(a['pendentes']) - 8}\n", ""))
    if a.get("ultima_instalacao"):
        out.append((f" Última instalada .... {a['ultima_instalacao']} (há {a['dias_desde_ultima']} dias)\n", ""))
    return out


def secao_dispositivos(d):
    if "dispositivos" not in d:
        return []
    disp = d["dispositivos"]
    out = [("\nDISPOSITIVOS E DRIVERS\n", "titulo")]
    if disp is None:
        out.append(("   Verificação disponível apenas no Windows.\n", ""))
    elif not disp["itens"]:
        out.append(("   Nenhum dispositivo com erro de driver.\n", ""))
    for i in (disp or {}).get("itens", []):
        out.append((f"   {i['nome'][:44]:<44} {i['classe']:<12} código {i['codigo']}: {i['descricao']}\n", ""))
    return out


def secao_eventos(d):
    if "eventos" not in d:
        return []
    e = d["eventos"]
    out = [("\nERROS RECENTES DO SISTEMA (7 dias)\n", "titulo")]
    if not e:
        out.append(("   Não foi possível ler os registros neste sistema.\n", ""))
        return out
    nomes = {"falhas_sistema": "Falhas graves (tela azul/kernel panic)", "desligamentos": "Desligamentos inesperados",
             "disco": "Erros de disco", "travamentos": "Travamentos de programas"}
    for chave, rotulo in nomes.items():
        if chave in e:
            c = e[chave]
            ult = f"  (último: {c['ultimo']})" if c.get("ultimo") else ""
            out.append((f"   {rotulo:<40} {c['n']}{ult}\n", ""))
    return out


EXPLICA_QUEDA = {
    "energia": "apagou de uma vez (tomada, carregador, bateria, placa ou calor)",
    "botao": "travou e foi desligado segurando o botão",
    "tela_azul": "tela azul (erro grave do sistema)",
    "suspensao": "caiu ao suspender ou ao voltar da suspensão",
    "temperatura": "o hardware desligou por excesso de calor",
    "travamento": "o sistema parou de responder",
    "outro": "causa não identificada",
}


def secao_energia(d):
    if "energia" not in d:
        return []
    e = d["energia"]
    out = [("\nDESLIGAMENTOS INESPERADOS (30 dias)\n", "titulo")]
    if not e:
        out.append(("   Não foi possível ler os registros neste sistema.\n", ""))
    else:
        if e.get("desligamentos_normais") is not None:
            out.append((f" Desligamentos normais (pelo menu) ... {e['desligamentos_normais']}\n", ""))
        out.append((f" Desligamentos inesperados ........... {len(e['quedas'])}\n", ""))
        for tipo, n in e["contagem"].items():
            if n:
                out.append((f"   {energia_nome(tipo):<36} {n}\n", "falha" if tipo in ("energia", "temperatura") else "atencao"))
        if e["quedas"]:
            out.append(("\n Quando aconteceu:\n", ""))
        for q in e["quedas"][:15]:
            cod = f" [{q['codigo']}]" if q.get("codigo") else ""
            out.append((f"   {q['quando']}  {EXPLICA_QUEDA[q['tipo']]}{cod}\n", ""))
    b = d.get("bateria") or {}
    if b.get("presente") and b.get("oscilacoes") is not None:
        out.append(("\nCARREGADOR (7 dias)\n", "titulo"))
        ult = f" (última em {b['oscilacao_ultima']})" if b.get("oscilacao_ultima") else ""
        out.append((f" Oscilações tomada/bateria ... {b['oscilacoes']}{ult}\n", "atencao" if b["oscilacoes"] >= 3 else ""))
        out.append(("   Oscilação = a energia trocou de tomada para bateria e voltou em menos de 1 minuto.\n", "suave"))
    return out


def secao_temperatura(d):
    if "temperatura" not in d:
        return []
    t = d["temperatura"]
    out = [("\nTEMPERATURA\n", "titulo")]
    if not t:
        out.append(("   Não foi possível ler as temperaturas neste sistema.\n", ""))
        return out
    freio = t.get("freio")
    if freio:
        motivos = freio.get("motivos", [])
        if "calor" in motivos:
            out.append((f" Freio do processador ....... {freio['limite_pct']}% do desempenho, por CALOR\n", "atencao"))
        elif motivos:
            nomes = {"energia": "limite de energia (normal em notebook)", "dependencia": "outro componente"}
            out.append((f" Freio do processador ....... {freio['limite_pct']}% do desempenho, por "
                        f"{', '.join(nomes.get(m, m) for m in motivos)}\n", ""))
        else:
            out.append((" Freio do processador ....... nenhum\n", ""))
        out.append(("   Informado pelo próprio processador ao Windows. O calor costuma aparecer com o computador\n"
                    "   trabalhando pesado: use o Monitoramento para acompanhar.\n", "suave"))
    limite = t.get("limite_velocidade_pct")
    if limite is not None:
        txt = "normal (100%)" if limite >= 100 else f"REDUZIDA para {limite}% por causa do calor"
        out.append((f" Limite da zona térmica ..... {txt}\n", "" if limite >= 100 else "atencao"))
    for z in t.get("zonas", []):
        if z.get("fixo"):
            out.append((f" Zona térmica {z['nome']:<10} {z['temp_c']} °C (valor fixo do firmware, não é medição real)\n", "suave"))
        else:
            out.append((f" Zona térmica {z['nome']:<10} {z['temp_c']} °C\n", _nivel_temp(z["temp_c"], 85, 95)))
    for g in t.get("gpus", []):
        extra = f" (alerta em {g['temp_alerta_c']} °C)" if g.get("temp_alerta_c") else ""
        rpm = f", ventoinha {g['ventoinha_rpm']} RPM" if g.get("ventoinha_rpm") else ""
        out.append((f" Vídeo: {g['nome']} ... {g['temp_c']} °C{extra}{rpm}\n", _nivel_temp(g["temp_c"], 85, 95)))
    if not any(not z.get("fixo") for z in t.get("zonas", [])) and not t.get("gpus"):
        out.append(("   Este computador não informa a temperatura em graus ao sistema sem programas do fabricante.\n"
                    "   Placas de vídeo integradas e a maioria dos notebooks não expõem esse dado.\n", "suave"))
    return out


def _nivel_temp(c, atencao, falha):
    return "falha" if c >= falha else "atencao" if c >= atencao else ""


def energia_nome(tipo):
    from .coletores.energia import NOMES
    return NOMES.get(tipo, tipo)


def secao_boot(d):
    if "boot" not in d:
        return []
    b = d["boot"]
    out = [("\nTEMPO DE INICIALIZAÇÃO\n", "titulo")]
    if not b:
        out.append(("   Sem dados (disponível no Windows; pode exigir executar como administrador).\n", ""))
        return out
    out.append((f" Última inicialização .. {b['ultimo_s']} s (média de {b['medidas']}: {b['media_s']} s)\n", ""))
    if b["ofensores"]:
        out.append((" O que mais atrasou:\n", ""))
        for o in b["ofensores"]:
            out.append((f"   {o['nome'][:40]:<40} {o['tipo']:<9} +{o['atraso_s']} s\n", ""))
    return out


def secao_seguranca(d):
    if "seguranca" not in d:
        return []
    sg = d["seguranca"]
    out = [("\nSEGURANÇA\n", "titulo")]
    if not sg or not sg.get("verificacoes"):
        out.append(("   Não foi possível verificar neste sistema.\n", ""))
        return out
    for i in sg["verificacoes"]:
        marca, tag = (("[ OK ]", "ok") if i["ok"] else ("[ !! ]", "atencao")) if i["ok"] is not None else ("[ -- ]", "")
        out.append((f" {marca} {i['nome']}", tag))
        out.append((f"  {i['detalhe']}\n", ""))
    return out


def secao_hardware(d):
    if "hardware" not in d:
        return []
    h = d["hardware"]
    out = [("\nHARDWARE\n", "titulo")]
    if not h:
        out.append(("   Não foi possível ler o hardware neste sistema.\n", ""))
        return out
    marca = " ".join(x for x in (h.get("fabricante"), h.get("modelo")) if x)
    linhas = [("Computador", marca), ("Número de série", h.get("serie")),
              ("Placa-mãe / chip", h.get("placa")),
              ("BIOS / firmware", " · ".join(x for x in (h.get("bios"), h.get("bios_data")) if x))]
    for rotulo, valor in linhas:
        if valor:
            out.append((f" {rotulo:<17} {valor}\n", ""))
    if h.get("ram_texto"):
        out.append((f" {'Memória':<17} {h['ram_texto']}\n", ""))
    mods = h.get("ram_modulos") or []
    if mods:
        slots = f" de {h['slots']} slots" if h.get("slots") else ""
        out.append((f" {'Memória':<17} {len(mods)} pente(s){slots}\n", ""))
        for m in mods:
            extra = " ".join(x for x in (m.get("tipo"), f"{m['mhz']} MHz" if m.get("mhz") else None) if x)
            out.append((f"{'':<19}- {m['gb']} GB {extra}\n", ""))
    for g in h.get("gpus", []):
        drv = f" · driver {g['driver']}" if g.get("driver") else ""
        data = f" ({g['data']})" if g.get("data") else ""
        out.append((f" {'Vídeo':<17} {g['nome']}{drv}{data}\n", ""))
    return out


def _linha_freio_monitor(f):
    if not f:
        return []
    if f["calor_tempo_pct"]:
        return [(f" Calor ..... freado por calor em {f['calor_tempo_pct']}% do tempo "
                 f"(mínimo {f['calor_limite_min']}% do desempenho)\n", "atencao")]
    return [(" Calor ..... sem freio por calor\n", "")]


def secao_monitor(d):
    m = d.get("monitor")
    if not m:
        return []
    out = [(f"\nMONITORAMENTO ({m['duracao_s']} s)\n", "titulo"),
           (f" CPU ....... média {m['cpu_media']}%  pico {m['cpu_pico']}%\n", ""),
           (f" RAM ....... média {m['ram_media']}%  pico {m['ram_pico']}%\n", ""),
           (f" Disco ..... média {m['disco_media_mb_s']} MB/s  pico {m['disco_pico_mb_s']} MB/s\n", ""),
           *_linha_freio_monitor(m.get("freio")),
           ("\n Processos que mais usaram CPU (média):\n", "")]
    for p in m["top_cpu"]:
        out.append((f"   {p['nome'][:28]:<28} {p['cpu_media']:>5}%\n", ""))
    out.append(("\n Processos com maior pico de RAM:\n", ""))
    for p in m["top_ram"]:
        out.append((f"   {p['nome'][:28]:<28} {p['ram_max']:>5}%\n", ""))
    return out


def secao_processos(d):
    out = [("\nTOP PROCESSOS (CPU)\n", "titulo")]
    for p in d["processos"]["por_cpu"]:
        out.append((f"   {p['nome'][:28]:<28} {p['cpu_percent']:>5}%\n", ""))
    out.append(("\nTOP PROCESSOS (RAM)\n", "titulo"))
    for p in d["processos"]["por_ram"]:
        out.append((f"   {p['nome'][:28]:<28} {p['ram_percent']:>5}%\n", ""))
    return out


def _secoes_tecnicas(d):
    return (secao_inicializacao(d) + secao_bateria(d) + secao_rede(d) + secao_limpeza(d) + secao_atualizacoes(d) + secao_dispositivos(d) + secao_eventos(d) + secao_energia(d) + secao_temperatura(d) + secao_boot(d) + secao_seguranca(d) + secao_hardware(d) + secao_monitor(d) + secao_processos(d))


def montar_linhas(d):
    return secao_inventario(d) + secao_diagnostico(d) + _secoes_tecnicas(d)


def linhas_detalhes(d):
    """Tudo menos a lista do diagnóstico (o relatório HTML mostra os problemas em cartões)."""
    return secao_inventario(d) + _secoes_tecnicas(d)


def montar_texto(d):
    return "".join(t for t, _ in montar_linhas(d))


def abas(d):
    """Texto de cada página da janela."""
    return {
        "Resumo": secao_inventario(d) + secao_diagnostico(d),
        "Inicialização": secao_inicializacao(d) + secao_boot(d),
        "Discos": secao_discos(d),
        "Bateria": secao_bateria(d),
        "Energia": secao_energia(d),
        "Temperatura": secao_temperatura(d),
        "Rede": secao_rede(d),
        "Sistema": secao_atualizacoes(d) + secao_dispositivos(d) + secao_eventos(d),
        "Segurança": secao_seguranca(d),
        "Hardware": secao_hardware(d),
        "Monitoramento": secao_monitor(d),
        "Processos": secao_processos(d),
    }
