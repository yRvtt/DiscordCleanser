# 🛡️ DiscordCleanser v2 

O **DiscordCleanser** é uma ferramenta de gerenciamento, automação e limpeza de contas Discord de alta performance. Desenvolvido com uma interface moderna inspirada em Web Apps , oferece ferramentas poderosas para usuários avançados.

---

## 🚀 Funcionalidades

### 🧼 Limpeza e DMs
*   **Mass Cleaner**: Delete suas mensagens de qualquer canal em massa.
*   **Unfriend All**: Remova todos os amigos da conta com um clique.
*   **Leave All Guilds**: Saia de todos os servidores instantaneamente.
*   **Clear DMs**: Feche todas as suas conversas privadas.

### ☢️ Gerenciamento e Reset
*   **Reset Total**: Deleta todos os canais de um servidor e recria novos (Nuke).
*   **Limpar Membros**: Bane todos os membros do servidor de uma vez.
*   **Clonagem**: Copia toda a estrutura de canais de um servidor para outro.

### 👤 Perfil e Customização
*   **Gestão de Perfil**: Altere Nome, Bio e Avatar diretamente pelo app.
*   **Status Customizado**: Defina frases de status personalizadas.
*   **Rich Presence**: Mostra sua atividade no perfil do Discord com botões interativos.

### ⚡ Performance
*   **Velocidade Ajustável**: Controle o delay entre as ações para maior segurança ou rapidez.
*   **UI Snappy**: Interface ultra-rápida e otimizada sem lag.

---

## 🛠️ Como Instalar e Rodar

### Pré-requisitos
*   Python 3.8 ou superior instalado.

### Instalação
1. Clone o repositório ou baixe os arquivos.
2. Instale as dependências necessárias:
   ```bash
   pip install PyQt5 requests websocket-client
   ```

### Rodando o Script
```bash
python main.py
```

### Criando o Executável (.exe)
Para gerar o seu próprio arquivo `.exe`, basta rodar o compilador incluso:
```bash
python compilador.py
```
O arquivo final será gerado na pasta raiz como `DiscordCleanser_v2.exe`.

---

## ⚙️ Configuração do RPC (Atividade)

Para que a foto apareça no seu status de atividade:
1. Vá ao [Discord Developer Portal](https://discord.com/developers/applications).
2. Crie uma aplicação ou use o ID `1501461411963080796`.
3. Em **Rich Presence > Art Assets**, suba uma imagem chamada **`logo`**.
4. Reinicie o aplicativo.

---

## ⚠️ Aviso de Isenção

O uso de self-bots viola os Termos de Serviço do Discord. Esta ferramenta foi criada para fins educacionais e de teste. O desenvolvedor não se responsabiliza por banimentos ou mau uso da ferramenta. Use com moderação e responsabilidade.

---

## ⭐ Créditos
Desenvolvido por [RevoltadoxDK](https://github.com/RevoltadoxDK/DiscordCleanser)
