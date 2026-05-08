<!--
  RevoltadoxDK / DiscordCleanser
  Projeto educacional / open-source
-->

<h1 align="center">DiscordCleanser</h1>

<p align="center">
  <em>Estudo em Python + PyQt5 sobre como construir uma GUI de chamadas REST autenticadas.</em><br>
  <sub>Projeto educacional / open-source — leia o aviso abaixo antes de usar.</sub>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/PyQt5-GUI-41CD52?style=for-the-badge&logo=qt&logoColor=white" />
  <img src="https://img.shields.io/badge/license-MIT-yellow?style=for-the-badge" />
  <img src="https://img.shields.io/badge/educational-only-blue?style=for-the-badge" />
</p>

---

## Aviso importante

> **Este repositorio e um exercicio academico** sobre como uma GUI em Python conversa com APIs REST autenticadas, threading com `QThread`, organizacao de codigo em modulos e empacotamento com PyInstaller.
>
> O codigo demonstra requisicoes a endpoints da API HTTP do Discord. **A automacao de uma conta de usuario (self-bot) e proibida pelos [Termos de Servico do Discord](https://discord.com/terms)**. Usar ferramentas como esta em uma conta real pode resultar em **banimento permanente** da sua conta Discord.
>
> Nao use este software em conta real. Para apagar mensagens em massa de forma legitima, prefira:
>
> - Excluir manualmente a conversa pela interface oficial
> - Usar o **Data Privacy** do Discord para solicitar exclusao de dados
> - Usar **bots oficiais** (com Bot Token, nao User Token) em servidores em que voce e admin
>
> O autor disponibiliza o codigo apenas como referencia tecnica. **Voce assume toda a responsabilidade pelo uso.**

## O que se aprende lendo o codigo

| Topico | Onde |
|---|---|
| Janelas PyQt5 com layout escuro custom | `gui.py` |
| Worker em thread para nao travar a UI | `worker.py` |
| Chamadas HTTP com `requests` + headers de autenticacao | `deleter.py`, `dm_tools.py` |
| Empacotamento em `.exe` com PyInstaller | `DiscordCleanser.spec` |
| Carregar e mostrar token oculto (`QLineEdit.Password`) | `gui.py` |

## Estrutura

```
DiscordCleanser/
├── main.py           # entrypoint (carrega a GUI)
├── gui.py            # PyQt5 - janela principal
├── worker.py         # QThread que processa em background
├── deleter.py        # exemplo: requests autenticadas DELETE
├── dm_tools.py       # exemplo: requests autenticadas POST/GET
├── about.py          # janela "sobre"
├── icon.ico
├── interface.png
└── sobre.png
```

## Como rodar (estudo local)

```bash
git clone https://github.com/RevoltadoxDK/DiscordCleanser.git
cd DiscordCleanser
pip install PyQt5 requests
python main.py
```

## Licenca

[MIT](LICENSE). Livre para estudar e adaptar — **respeite os ToS das plataformas que voce automatizar.**

## Autor

**Arthur (yRvt)** — [@RevoltadoxDK](https://github.com/RevoltadoxDK) · [yrvt.com.br](https://yrvt.com.br)
