# DiscordCleanser - Worker para deletar mensagens em thread
# Desenvolvido por yrvt - https://github.com/RevoltadoxDK

import requests
import time
from PyQt5.QtCore import QThread, pyqtSignal


class DeletionWorker(QThread):
    log_signal = pyqtSignal(str)

    def __init__(self, token, channel_id, keyword=""):
        super().__init__()
        self.token = token
        self.channel_id = channel_id
        self.keyword = keyword

    def run(self):
        headers = {
            "Authorization": self.token,
            "User-Agent": "Mozilla/5.0"
        }

        base_url = f"https://discord.com/api/v9/channels/{self.channel_id}/messages"
        params = {"limit": 100}
        total_deleted = 0
        last_message_id = None

        while True:
            if last_message_id:
                params["before"] = last_message_id

            response = requests.get(base_url, headers=headers, params=params)
            if response.status_code != 200:
                self.log_signal.emit(f"⚠️ Erro ao buscar mensagens: {response.status_code}")
                break

            messages = response.json()
            if not messages:
                self.log_signal.emit("✅ Canal limpo. Nenhuma mensagem restante.")
                break

            for msg in messages:
                last_message_id = msg["id"]
                content = msg.get("content", "")

                if self.keyword and self.keyword.lower() not in content.lower():
                    continue

                self.log_signal.emit(f"📝 {content.strip()[:80]}")

                del_url = f"{base_url}/{msg['id']}"
                del_res = requests.delete(del_url, headers=headers)

                if del_res.status_code == 204:
                    total_deleted += 1
                    self.log_signal.emit(f"✅ {msg['id']} deletada.")
                elif del_res.status_code == 429:
                    retry_after = del_res.json().get("retry_after", 5)
                    self.log_signal.emit(f"⏳ Rate limit. Aguardando {retry_after:.1f}s...")
                    time.sleep(retry_after)
                elif del_res.status_code == 403:
                    continue  # Silenciosamente ignora mensagens de outros usuários
                else:
                    self.log_signal.emit(f"❌ Erro {del_res.status_code} ao deletar {msg['id']}")

                time.sleep(0.5)  # pequeno delay para respeitar a API

        self.log_signal.emit(f"🔚 Fim. {total_deleted} mensagens deletadas.")
