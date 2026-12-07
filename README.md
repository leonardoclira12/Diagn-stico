# 🖥️ Diagnóstico

> **Descubra por que o seu computador está lento, em linguagem simples.**
> Aplicativo gratuito para **Windows e macOS** que examina o computador, aponta as causas prováveis de lentidão e sugere o que fazer. Funciona 100% no seu computador, sem enviar dados para a internet e sem depender de inteligência artificial.

Projeto desenvolvido para a disciplina **Projetos – Desenvolvimento de Software para a Sociedade** (modalidade: *projeto novo*). Versão atual: **0.3.0**.

> [!IMPORTANT]
> ### 🎬 Vídeo e 📄 documentação do projeto
>
> - 🎬 **Vídeo de apresentação:** **[▶ Assistir no Google Drive](https://drive.google.com/file/d/10Tk5Udnz8yC-5B7mUg5Cfe_MLMWWSC2o/view?usp=drive_link)**
> - 📄 **Documentação do projeto:** **[Ler em PDF](docs/apresentacao/Documentacao-Diagnostico.pdf)** · [Baixar em Word (.docx)](docs/apresentacao/Documentacao-Diagnostico.docx)
> - 📊 **Apresentação:** [Slides (.pptx)](docs/apresentacao/Apresentacao-Diagnostico.pptx) · [Roteiro de fala (PDF)](docs/apresentacao/Roteiro-Diagnostico.pdf)
> - 🪧 **Banner:** [Banner (PDF)](docs/apresentacao/Banner-Diagnostico.pdf)

![Tela de resumo do aplicativo](docs/img/01-resumo.png)

---

## 📑 Sumário

1. [Sobre o projeto](#1--sobre-o-projeto)
2. [Funcionalidades](#2--funcionalidades)
3. [Capturas de tela](#3--capturas-de-tela)
4. [Instalação e uso](#4--instalação-e-uso)
5. [Como funciona (arquitetura)](#5--como-funciona-arquitetura)
6. [Tecnologias e justificativas](#6--tecnologias-e-justificativas)
7. [Privacidade e segurança](#7--privacidade-e-segurança)
8. [Limitações conhecidas](#8--limitações-conhecidas)
9. [Gestão do projeto no GitHub](#9--gestão-do-projeto-no-github)
10. [Roadmap](#10--roadmap)
11. [Equipe e contexto acadêmico](#11--equipe-e-contexto-acadêmico)
12. [Referências](#12--referências)

---

## 1. 📋 Sobre o projeto

### Problema identificado

Quando o computador fica lento, muita gente conclui que ele está "velho" e que precisa ser trocado. Na prática, a causa costuma ser simples e corrigível: programas demais abrindo junto com o sistema, disco quase cheio, HD mecânico em vez de SSD, atualização pendente, driver com defeito, bateria desgastada, superaquecimento ou rede instável.

O difícil é **descobrir** qual é a causa. Isso exige conhecimento técnico, vários programas diferentes e comandos que mudam entre Windows e Mac. Quem não tem esse conhecimento acaba gastando dinheiro com equipamento novo sem necessidade, ou convivendo com a lentidão.

### Solução proposta

Um aplicativo que faz **uma verificação completa, peça por peça**, e entrega:

- uma **nota geral** (Saudável, Atenção ou Crítico) para entender o estado do computador em poucos segundos;
- a lista do **que está pesando**, cada item com uma **sugestão de como resolver**;
- **explicações curtas** em cada bloco da tela, para o usuário entender o que está vendo, sem esconder os **dados técnicos** para quem quer o detalhe;
- um **relatório** em HTML ou texto, e um **resumo pronto para colar em um chamado** de suporte;
- um **histórico** para comparar o antes e o depois de cada correção.

### Público-alvo

- Pessoas comuns, sem conhecimento técnico, com computador lento;
- Quem presta suporte informal (família, vizinhos, colegas);
- Escolas, associações, ONGs e microempresas sem equipe de TI;
- Profissionais de suporte, que ganham um relatório pronto para o chamado.

### Impacto social

| Dimensão | Como o projeto contribui |
|----------|--------------------------|
| **Economia** | Ajuda a corrigir o problema antes de gastar com equipamento novo, o que importa principalmente para quem tem pouco orçamento. |
| **Meio ambiente** | Prolongar a vida útil de computadores que ainda funcionam reduz a geração de lixo eletrônico. |
| **Inclusão digital** | Traduz termos técnicos para linguagem simples, tornando o diagnóstico acessível a quem não é da área. |
| **Instituições com poucos recursos** | Gratuito e local: escolas e ONGs podem manter seus equipamentos sem depender de serviços pagos. |
| **Privacidade** | Nada é enviado para servidores: o diagnóstico acontece no próprio computador. |

> O impacto descrito acima é o **potencial** da solução. A validação com usuários reais está no [roadmap](#10--roadmap).

### Definição do MVP

As três funcionalidades essenciais, que já estão entregues:

1. **Diagnóstico com nota geral** e causas prováveis de lentidão, com sugestões;
2. **Monitoramento com duração à escolha**, com gráficos ao vivo, para pegar picos que um teste rápido perde;
3. **Relatório** salvo em arquivo.

O restante (energia, temperatura, histórico, ações, limpeza, bateria, rede, segurança, hardware etc.) são evoluções sobre esse núcleo.

---

## 2. ✨ Funcionalidades

| Área | O que faz | Windows | Mac |
|------|-----------|:-------:|:---:|
| **Nota geral** | Pontuação de 0 a 100: Saudável (100), Atenção (60–89), Crítico (até 59), com a variação desde o último diagnóstico | ✅ | ✅ |
| **Resumo** | CPU, memória e disco em medidores, o que está pesando, faixa de status por área e destaque para o problema crítico | ✅ | ✅ |
| **Inicialização** | Programas que abrem com o sistema (só os ativos contam), tempo de boot e o que mais atrasou | ✅ | ✅ (sem boot) |
| **Gerenciar inicialização** | Desativar e reativar programas, do mesmo jeito que o Gerenciador de Tarefas | ✅ | — (atalho) |
| **Discos** | Tipo (SSD ou HD), saúde e partições | ✅ | ✅ |
| **Bateria** | Desgaste, ciclos de carga e carga atual | ✅ | ✅ |
| **Energia** 🆕 | Desligamentos inesperados dos últimos 30 dias com a causa provável de cada um e carregador oscilando | ✅ | ✅ |
| **Temperatura** 🆕 | Se o processador está sendo **freado por calor** (sem driver) e temperatura de placas de vídeo dedicadas | ✅ | ✅ (parcial) |
| **Rede** | Latência, perda de conexão, tempo de DNS e **limpar cache de DNS** | ✅ | ✅ |
| **Sistema** | Atualizações pendentes, reinício pendente, dispositivos com driver com erro e erros recentes | ✅ | ✅ (parcial) |
| **Segurança** | Antivírus e firewall (Windows); FileVault, firewall, SIP e Gatekeeper (Mac) | ✅ | ✅ |
| **Hardware** | Modelo, número de série, placa-mãe, BIOS, memória e placa de vídeo | ✅ | ✅ |
| **Monitoramento** | Acompanha por um tempo escolhido (de 5 s a 1 h) com gráficos ao vivo e mede quanto do tempo o processador ficou freado por calor | ✅ | ✅ |
| **Processos** | Programas que mais consomem CPU e memória e **encerrar um programa** (processos do sistema são protegidos) | ✅ | ✅ |
| **Limpeza** | Estimativa e remoção de arquivos temporários, só com confirmação | ✅ | ✅ |
| **Ferramentas** | Atalhos para as ferramentas do sistema e reabrir como administrador | ✅ | ✅ (atalhos) |
| **Histórico** 🆕 | Evolução da nota e o que foi resolvido ou apareceu desde o diagnóstico anterior | ✅ | ✅ |
| **Relatório** | Salva em **HTML** (com cores, pronto para imprimir) ou `.txt` | ✅ | ✅ |
| **Copiar p/ chamado** 🆕 | Resumo curto (computador, nota e problemas) copiado para colar em um chamado | ✅ | ✅ |

### Principais regras do diagnóstico

O diagnóstico usa **regras simples e transparentes** (sem IA), que qualquer pessoa pode ler em [`diagnostico/analise.py`](diagnostico/analise.py):

| Item | Atenção | Crítico |
|------|---------|---------|
| CPU em uso | 70% ou mais | 90% ou mais |
| Memória RAM em uso | 80% ou mais | 90% ou mais, ou menos de 1 GB livre |
| Espaço no disco | 85% ou mais | 95% ou mais, ou menos de 5 GB livres |
| Programas **ativos** na inicialização | 10 ou mais | 20 ou mais |
| Tempo de boot | 90 s ou mais | 180 s ou mais |
| Bateria (capacidade restante) | menos de 80% | menos de 60% |
| Rede | latência de 120 ms ou mais, perda de 20% ou mais | latência de 300 ms ou mais, perda de 40% ou mais |
| Atualizações | 5 ou mais pendentes, reinício pendente ou última há mais de 90 dias | — |
| Erros recentes (7 dias) | travamentos frequentes | tela azul / *kernel panic*, erros de disco repetidos |
| Desligamentos por perda de energia (30 dias) | 1 ou 2 | 3 ou mais |
| Desligamentos por superaquecimento (Mac) | — | 1 ou mais |
| Travou e foi desligado no botão / falhou ao suspender | 2 ou mais | — |
| Carregador oscilando (7 dias) | 3 ou mais vezes | — |
| Processador freado por calor (agora) | abaixo de 100% | abaixo de 70% |
| Freado por calor no Monitoramento | 5% do tempo ou mais | 30% do tempo ou mais |
| Placa de vídeo | limite de alerta do driver (ou 85 °C) | máximo do driver − 5 °C (ou 95 °C) |

**Como o app descobre a causa de cada desligamento (Windows):** quando o computador volta depois de apagar sem desligar direito, o Windows grava o evento *Kernel-Power 41* com detalhes do que aconteceu antes:

| Detalhe do evento | Causa provável |
|---|---|
| `BugcheckCode` diferente de 0 | Tela azul |
| Botão de energia pressionado ou segurado | Travou e alguém desligou no botão |
| `SleepInProgress` diferente de 0 | Caiu ao suspender ou ao voltar da suspensão |
| Tudo zerado | Perdeu energia de uma vez: tomada, carregador, bateria, placa ou superaquecimento |

---

## 3. 🖼️ Capturas de tela

> As imagens abaixo usam **dados de demonstração** de um notebook fictício com problemas, para mostrar como o aplicativo apresenta os alertas.

| Boas-vindas | Resumo |
|:-----------:|:------:|
| ![Boas-vindas](docs/img/00-boas-vindas.png) | ![Resumo](docs/img/01-resumo.png) |

| Energia: desligamentos e carregador | Monitoramento com freio por calor |
|:-----------------------------------:|:---------------------------------:|
| ![Energia](docs/img/02-energia.png) | ![Monitoramento](docs/img/03-monitoramento.png) |

| Histórico: antes e depois | Limpeza de temporários |
|:-------------------------:|:----------------------:|
| ![Histórico](docs/img/05-historico.png) | ![Limpeza](docs/img/04-limpeza.png) |

| Gerenciar programas da inicialização |
|:------------------------------------:|
| ![Inicialização](docs/img/06-inicializacao.png) |

---

## 4. 🚀 Instalação e uso

### Opção A: executável pronto (não precisa instalar Python)

O executável é gerado automaticamente pelo **GitHub Actions** a cada atualização da `main`, depois que os testes passam.

1. No repositório, abra a aba **Actions** e entre na execução mais recente **Gerar executáveis** (com ✅).
2. Na seção **Artifacts**, baixe **Diagnostico-Windows** (ou **Diagnostico-Mac**).
3. Extraia o `.zip` e abra o programa:
   - **Windows:** `Diagnostico.exe`. Se aparecer o aviso azul do SmartScreen, clique em **Mais informações → Executar assim mesmo** (o programa não é assinado digitalmente).
   - **Mac:** o `.zip` baixado contém outro `Diagnostico-Mac.zip`; extraia-o e abra o app com **clique direito → Abrir** na primeira vez.

> Para baixar os arquivos da aba **Artifacts** é preciso estar logado no GitHub.

### Opção B: rodar a partir do código-fonte

**Requisitos:** Python 3.10 ou superior (testado com 3.12) com `tkinter` (já vem no instalador oficial do Python para Windows e macOS; no Linux: `sudo apt install python3-tk`).

```bash
git clone https://github.com/leonardoclira12/Diagn-stico.git
cd Diagn-stico
pip install -r requirements.txt

python run_gui.py          # abre a janela
python -m diagnostico      # versão de terminal (menu)
```

Para rodar os testes automatizados:

```bash
pip install -r requirements-dev.txt
python -m pytest
```

### Opção C: gerar o seu próprio executável

- **Windows:** dê dois cliques em `build_windows.bat`. O resultado fica em `dist\Diagnostico.exe`.
- **Mac:** execute `./build_mac.sh`. O resultado fica em `dist/Diagnostico.app`.

O ícone do app fica em `diagnostico/recursos/` e pode ser gerado de novo com `python ferramentas/gerar_icone.py` (precisa do Pillow).

### Guia rápido de uso

1. Clique em **EXECUTAR DIAGNÓSTICO** e aguarde alguns segundos.
2. Veja a **nota geral**, o destaque do problema mais grave e o cartão **O que está pesando**, com a sugestão de cada item. Clique em uma área da faixa de status para ir direto aos detalhes.
3. Explore as páginas do menu lateral. A **bolinha amarela ou vermelha** ao lado do nome indica onde há problema, e cada bloco tem uma explicação curta do que significa.
4. Em **Monitoramento**, escolha o tempo (ex.: `30 segundos`, `5 minutos`, `1h`) e clique em **MONITORAR**. Use o computador normalmente (ou com o programa que deixa ele lento) para pegar picos e o **freio por calor**.
5. Para corrigir pelo próprio app, sempre com confirmação:
   - **Inicialização → Gerenciar programas**: desative o que não precisa abrir sozinho (dá para reativar depois);
   - **Processos → Encerrar um programa**;
   - **Rede → Limpar cache de DNS**;
   - **Limpeza → CALCULAR ESPAÇO**, marque o que deseja e confirme.
6. Execute o diagnóstico de novo e veja em **Histórico** o que foi resolvido.
7. Use **Salvar relatório** (HTML ou TXT) ou **Copiar p/ chamado** para registrar o resultado.

💡 **Dica (Windows):** em **Ferramentas → Reabrir como administrador** o aplicativo libera dados que exigem permissão elevada, como o tempo de boot, e permite alterar programas da inicialização que valem para todos os usuários.

---

## 5. 🏗️ Como funciona (arquitetura)

```
┌──────────────────────────────────────────────┐
│  INTERFACES                                  │
│  Janela (tkinter, tema escuro) · Terminal    │
└─────────────────────┬────────────────────────┘
                      │
                      ↓
┌──────────────────────────────────────────────┐
│  APRESENTAÇÃO + ANÁLISE + AÇÕES              │
│  Regras → nota, alertas e sugestões;         │
│  relatório HTML/TXT; histórico; ações com    │
│  confirmação                                 │
└─────────────────────┬────────────────────────┘
                      │
                      ↓
┌──────────────────────────────────────────────┐
│  COLETORES (um por componente)               │
│  psutil · PowerShell/CIM e contadores        │
│  (Windows) · system_profiler, pmset (Mac) ·  │
│  testes TCP/DNS                              │
└──────────────────────────────────────────────┘
```

### Estrutura de pastas

```
.
├── run_gui.py                 # ponto de entrada da janela (usado no .exe)
├── requirements.txt           # dependências (psutil)
├── requirements-dev.txt       # + pytest, para os testes
├── build_windows.bat          # gera o .exe
├── build_mac.sh               # gera o .app
├── .github/workflows/         # GitHub Actions: testes em todo PR e build dos executáveis
├── ferramentas/gerar_icone.py # desenha o ícone do app (PNG, ICO e ICNS)
├── tests/                     # testes automatizados (pytest)
└── diagnostico/
    ├── __main__.py            # versão de terminal
    ├── interface.py           # menu de terminal
    ├── gui.py                 # janela principal (menu lateral, páginas e janelas de ação)
    ├── tema.py                # tema escuro e componentes visuais (anel, gráficos, barras)
    ├── coleta.py              # reúne os coletores (leituras lentas em paralelo)
    ├── analise.py             # regras de diagnóstico, nota geral e área de cada alerta
    ├── apresentacao.py        # monta o texto de cada seção
    ├── monitor.py             # monitoramento com duração escolhida (inclui freio por calor)
    ├── relatorio.py           # relatório .txt, .html e resumo para chamado
    ├── historico.py           # histórico local de diagnósticos e comparação
    ├── acoes.py               # ações com confirmação (inicialização, processos, DNS)
    ├── atalhos.py             # atalhos do sistema e reabrir como administrador
    ├── recursos/              # ícone do app
    └── coletores/             # um módulo por componente
        ├── _exec.py           # execução segura de comandos e PowerShell
        ├── _d3dkmt.py         # temperatura da placa de vídeo (mesma interface do Gerenciador de Tarefas)
        ├── cpu.py · memoria.py · disco.py · processos.py · sistema.py
        ├── discos_fisicos.py · bateria.py · rede.py · hardware.py
        ├── inicializacao.py · boot.py · atualizacoes.py · dispositivos.py
        ├── eventos.py · energia.py · temperatura.py
        └── seguranca.py · limpeza.py
```

### Decisões de projeto

- **Regras em vez de IA:** cada alerta tem um motivo explicável e um limite visível no código. Isso dá previsibilidade, funciona offline e não depende de serviços externos.
- **Leitura e interpretação separadas:** cada coletor tem uma função que apenas *interpreta* a saída do sistema, o que permite testar as regras com dados simulados (veja `tests/`).
- **Coleta em paralelo:** medições de CPU e memória são feitas primeiro, sem concorrência, para não serem distorcidas; as leituras lentas (PowerShell, rede) rodam depois, em paralelo.
- **Temperatura sem driver:** ler o sensor de temperatura do processador exige instalar um driver de núcleo, que pede administrador e já foi bloqueado pelo antivírus em outros programas. Em vez disso, o app usa o que o **próprio processador informa ao Windows**: se ele está sendo freado e se o motivo é calor. É isso que deixa o computador lento, e funciona sem instalar nada.
- **Só leitura por padrão; ações sempre com confirmação e reversíveis quando possível:** desativar um programa da inicialização usa o mesmo mecanismo do Gerenciador de Tarefas (dá para reativar); nada é desinstalado.

---

## 6. 🧰 Tecnologias e justificativas

| Tecnologia | Uso | Por quê |
|------------|-----|---------|
| **Python 3** | Linguagem principal | Multiplataforma, ótima para leitura de sistema e rápida de evoluir em 3 meses |
| **psutil** | CPU, memória, disco, processos, bateria, rede | Biblioteca madura que funciona igual em Windows e Mac |
| **tkinter** | Interface gráfica | Já vem com o Python, sem dependência extra; componentes próprios para o tema escuro |
| **PowerShell / CIM e contadores de desempenho** | Leituras específicas do Windows | Acesso oficial a drivers, atualizações, eventos, segurança, hardware e freio do processador, com saída em JSON (independe do idioma do Windows) |
| **D3DKMT (gdi32.dll)** | Temperatura da placa de vídeo | Mesma interface do Gerenciador de Tarefas: não precisa de administrador nem de driver extra |
| **system_profiler, softwareupdate, pmset, log** | Leituras específicas do Mac | Ferramentas nativas do macOS |
| **pytest** | Testes automatizados | Testa as regras e os leitores com dados simulados, em Windows, Mac e Linux |
| **PyInstaller** | Gera o `.exe` e o `.app` | Entrega um executável que não exige Python instalado |
| **Pillow** | Ícone do app | Desenha o ícone e gera os formatos de Windows e Mac |
| **GitHub Actions** | Testes e build automático | Roda os testes em todo Pull Request e gera os executáveis de Windows e Mac sem precisar das duas máquinas |

---

## 7. 🔒 Privacidade e segurança

- **Tudo roda localmente.** O aplicativo não envia dados para nenhum servidor.
- **Conexões de rede feitas pelo app:** o teste de rede conecta aos servidores públicos `1.1.1.1` e `8.8.8.8` apenas para medir latência e resolve alguns nomes públicos para medir o DNS. No Windows, a busca de atualizações consulta o serviço do Windows Update, como o próprio sistema faz.
- **Histórico local:** um resumo de cada diagnóstico (data, nota, uso de CPU/RAM/disco e títulos dos problemas) fica em `historico.json`, na pasta de dados do usuário (`%LOCALAPPDATA%\Diagnostico` no Windows, `~/Library/Application Support/Diagnostico` no Mac). Nada sai do computador.
- **Ações que mudam o sistema** (todas pedem confirmação e dizem o resultado):
  - **desativar/reativar programa da inicialização:** grava a mesma chave que o Gerenciador de Tarefas (`StartupApproved`); nada é apagado;
  - **encerrar programa:** processos essenciais do sistema são recusados, e o app confere o nome antes de encerrar;
  - **limpar cache de DNS:** `ipconfig /flushdns` no Windows; no Mac, o próprio macOS pede a senha de administrador.
- **Limpeza com salvaguardas:**
  - pede **confirmação** antes de apagar;
  - remove apenas arquivos com **mais de 24 horas**;
  - atua **somente em pastas conhecidas** (temporários e caches); recusa a raiz do disco e a pasta pessoal;
  - **nunca segue atalhos** (links simbólicos) para fora dessas pastas;
  - ignora arquivos em uso.
- **Atenção ao compartilhar o relatório ou o resumo para chamado:** eles contêm o **nome do computador** e o **número de série**. Revise antes de enviar a terceiros.

---

## 8. ⚠️ Limitações conhecidas

- As leituras do **Windows** foram testadas em um notebook real com Windows 11. As do **Mac** foram construídas a partir da documentação oficial e testadas com **saídas simuladas**; a validação em Macs reais ainda é necessária.
- **Temperatura em graus do processador e da placa-mãe:** só é possível com um driver de núcleo (como o dos programas HWiNFO ou LibreHardwareMonitor), que o app deliberadamente **não instala**. Muitos notebooks informam ao Windows uma "zona térmica" com valor fixo (ex.: 27,85 °C); o app reconhece esse caso e o ignora. O que o app mostra é o **freio por calor**, informado pelo próprio processador, e a temperatura de placas de vídeo cujo driver a informa (normalmente as dedicadas).
- O freio por calor costuma aparecer só com o computador trabalhando pesado: uma leitura com a máquina parada raramente o pega. Por isso ele também é medido no **Monitoramento**.
- No Mac com chip Apple (M1, M2…), as temperaturas não são expostas sem administrador; o app mostra só o limite de velocidade por calor.
- Alguns dados (tempo de boot) e algumas ações (programas de inicialização de todos os usuários) podem exigir **executar como administrador**.
- No Mac, a leitura dos Itens de Login pode pedir permissão de Automação na primeira vez.
- Os executáveis **não são assinados digitalmente**, então o Windows e o macOS mostram avisos na primeira execução.
- A busca de atualizações pendentes pode levar alguns segundos a mais.
- O diagnóstico indica **causas prováveis**, não certezas: lentidão intermitente pede um monitoramento mais longo.

---

## 9. 💻 Gestão do projeto no GitHub

### Como o desenvolvimento é conduzido

- **Issues** para cada funcionalidade, correção ou tarefa, com etiquetas (`feature`, `bug`, `test`, `docs`, `visual`).
- **Quadro do GitHub Projects** ([Diagnóstico – desenvolvimento](https://github.com/users/leonardoclira12/projects/1)) com a situação de cada Issue (Todo → In Progress → Done).
- **Uma branch e um Pull Request por funcionalidade** (`feat/…`, `bugfix/…`, `fix/…`). O Pull Request fecha a Issue correspondente (`Closes #n`) ao entrar na `main`.
- **Testes automáticos em todo Pull Request** (GitHub Actions, em Windows, Mac e Linux). Os executáveis só são gerados depois que os testes passam.

### Marcos do desenvolvimento

| Marco | O que foi entregue |
|-------|--------------------|
| 1. Ideia e MVP | Coletores básicos, análise por regras, menu de terminal e relatório `.txt` |
| 2. Interface e entrega | Janela gráfica, scripts de build e GitHub Actions para gerar `.exe` e `.app` |
| 3. Novos diagnósticos | Programas de inicialização, discos (SSD/HD e saúde), monitoramento com tempo escolhido |
| 4. Visão completa | Nota geral, bateria, rede e limpeza de temporários |
| 5. Interface redesenhada | Tema escuro, menu lateral, gráficos ao vivo e explicações curtas |
| 6. Ferramentas de suporte | Atualizações, drivers, erros recentes, boot, segurança, hardware, atalhos e modo administrador |
| 7. Qualidade e versão 0.3.0 | Testes automatizados (#12), energia e carregador (#13), temperatura e freio por calor (#14, #21), relatório HTML (#15), histórico (#17), copiar para chamado (#18), ações com confirmação (#19), visual novo e ícone (#20) |

### Convenção de commits

Mensagens curtas e descritivas, no padrão [Conventional Commits](https://www.conventionalcommits.org/pt-br/v1.0.0/):

```
feat: adiciona leitura do tempo de boot
fix: ignora o System Idle Process na lista de processos
test: testes das regras de energia
docs: atualiza instruções de instalação
```

### Fluxo de branches

```
main              código estável, sempre com o aplicativo funcionando
feat/<nome>       nova funcionalidade
fix/<nome>        correção de erro
docs/<nome>       documentação
```

### Build automático

Cada Pull Request dispara o workflow [`build.yml`](.github/workflows/build.yml), que roda os testes em Windows, Mac e Linux. Na `main`, depois dos testes, ele gera os executáveis de Windows e de Mac. Se um deles falhar (por exemplo, por falta de máquina Mac disponível no GitHub), o outro continua.

---

## 10. 🗺️ Roadmap

- [x] Diagnóstico por regras com nota geral
- [x] Interface gráfica em tema escuro e versão de terminal
- [x] Monitoramento com duração escolhida e gráficos ao vivo
- [x] Bateria, rede, limpeza de temporários, segurança e hardware
- [x] Atualizações, drivers com erro, erros recentes e tempo de boot
- [x] Atalhos do sistema e reabrir como administrador
- [x] Executáveis gerados automaticamente (Windows e Mac)
- [x] Testes automatizados das regras de diagnóstico
- [x] Desligamentos inesperados com a causa provável e carregador oscilando
- [x] Freio do processador por calor (*thermal throttling*) e temperatura de placas de vídeo
- [x] Ações com confirmação (desativar programa de inicialização, encerrar processo, limpar cache de DNS)
- [x] Relatório em HTML, resumo para chamado e histórico de diagnósticos
- [x] Ícone próprio
- [ ] Validar o aplicativo com usuários reais e registrar o feedback ([#11](https://github.com/leonardoclira12/Diagn-stico/issues/11))
- [ ] Validar as leituras do Mac em equipamentos reais
- [ ] Ler as temperaturas do LibreHardwareMonitor quando ele estiver aberto (opcional, sem instalar driver pelo app)
- [ ] Assinatura digital dos executáveis

---

## 11. 👥 Equipe e contexto acadêmico

| Integrante | RA | Responsabilidades |
|------------|----|-------------------|
| **Leonardo Custodio De Lira** | 3024100370 | Desenvolvedor principal (full-stack): coleta, regras de diagnóstico e interface |
| **Zaiin De Carvalho Lieb** | 3024100756 | Testes e qualidade (QA): testes automatizados e validação no Windows e no Mac |
| **Gabriel Costa Viana** | 3023100497 | UI/UX: telas, ícones e prints de demonstração |
| **Julia Lima De Oliveira** | 3024102544 | Scrum Master e documentação: Issues, quadro do Projects, README e apresentação |

- **Disciplina:** Projetos – Desenvolvimento de Software para a Sociedade
- **Modalidade:** projeto novo
- **Escopo:** MVP funcional realista para 3 meses, com foco em qualidade e não em quantidade de recursos

---

## 12. 📚 Referências

1. [psutil, documentação oficial](https://psutil.readthedocs.io/)
2. [tkinter, documentação do Python](https://docs.python.org/3/library/tkinter.html)
3. [PyInstaller, documentação oficial](https://pyinstaller.org/)
4. [GitHub Actions, documentação](https://docs.github.com/actions)
5. [pytest, documentação oficial](https://docs.pytest.org/)
6. [Get-CimInstance, documentação da Microsoft](https://learn.microsoft.com/powershell/module/cimcmdlets/get-ciminstance)
7. [PEP_PPM_PERF_CONSTRAINTS: motivos do limite de desempenho do processador, Microsoft](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/pep_x/ns-pep_x-_pep_ppm_query_perf_constraints)
8. [Alerta do Microsoft Defender sobre o driver WinRing0](https://support.microsoft.com/en-us/windows/security/threat-malware-protection/microsoft-defender-antivirus-alert-vulnerabledriver-winnt-winring0)
9. [Conventional Commits](https://www.conventionalcommits.org/pt-br/v1.0.0/)
