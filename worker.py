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

        base_url = "https://discord.com/api/v9"
        messages_url = f"{base_url}/channels/{self.channel_id}/messages"
        params = {"limit": 100}
        total_deleted = 0
        last_message_id = None
        cache_failed_ids = set()

        # Primeiro: Pega o próprio ID do usuário
        user_res = requests.get(f"{base_url}/users/@me", headers=headers)
        if user_res.status_code != 200:
            self.log_signal.emit(f"❌ Erro ao obter ID do usuário: {user_res.status_code}")
            return
        user_id = user_res.json()["id"]
        self.log_signal.emit(f"👤 ID do usuário logado: {user_id}")

        def try_delete_message(msg_id):
            """Tenta deletar uma mensagem específica."""
            del_url = f"{messages_url}/{msg_id}"
            res = requests.delete(del_url, headers=headers)
            return res

        def flush_cache():
            """Tenta deletar todas as mensagens que falharam."""
            nonlocal cache_failed_ids, total_deleted
            while cache_failed_ids:
                for msg_id in list(cache_failed_ids):
                    res = try_delete_message(msg_id)
                    if res.status_code == 204:
                        total_deleted += 1
                        cache_failed_ids.remove(msg_id)
                        self.log_signal.emit(f"✅ (retry) Mensagem {msg_id} deletada.")
                    elif res.status_code == 429:
                        retry_after = res.json().get("retry_after", 5)
                        self.log_signal.emit(f"⏳ (retry) Rate limit. Aguardando {retry_after:.1f}s...")
                        time.sleep(retry_after)
                    elif res.status_code == 403:
                        cache_failed_ids.remove(msg_id)
                        self.log_signal.emit(f"🚫 Sem permissão para deletar {msg_id} (ignorado).")
                    else:
                        self.log_signal.emit(f"❌ (retry) Erro {res.status_code} ao tentar deletar {msg_id}.")

        # --- Começa a buscar mensagens ---
        while True:
            # Se tiver falhas, primeiro limpa o cache
            if cache_failed_ids:
                self.log_signal.emit(f"♻️ Limpando cache de {len(cache_failed_ids)} mensagens pendentes...")
                flush_cache()

            if last_message_id:
                params["before"] = last_message_id

            res = requests.get(messages_url, headers=headers, params=params)
            if res.status_code != 200:
                self.log_signal.emit(f"⚠️ Erro ao buscar mensagens: {res.status_code}")
                break

            messages = res.json()
            if not messages:
                self.log_signal.emit("✅ Nenhuma mensagem restante no canal.")
                break

            for msg in messages:
                last_message_id = msg["id"]
                content = msg.get("content", "")
                author_id = msg["author"]["id"]

                # Filtra para deletar apenas mensagens do usuário logado
                if author_id != user_id:
                    continue

                # Se tiver palavra-chave, também filtra
                if self.keyword and self.keyword.lower() not in content.lower():
                    continue

                self.log_signal.emit(f"📝 {content.strip()[:80]}")

                del_res = try_delete_message(msg["id"])

                if del_res.status_code == 204:
                    total_deleted += 1
                    self.log_signal.emit(f"✅ Mensagem {msg['id']} deletada.")
                elif del_res.status_code == 429:
                    retry_after = del_res.json().get("retry_after", 5)
                    self.log_signal.emit(f"⏳ Rate limit. Aguardando {retry_after:.1f}s...")
                    cache_failed_ids.add(msg["id"])
                    time.sleep(retry_after)
                elif del_res.status_code == 403:
                    self.log_signal.emit(f"🚫 Sem permissão para deletar {msg['id']}")
                else:
                    self.log_signal.emit(f"❌ Erro {del_res.status_code} ao deletar {msg['id']}")
                    cache_failed_ids.add(msg["id"])

            # Depois de cada página, tenta limpar cache
            flush_cache()

        # Finaliza conferindo o cache
        if cache_failed_ids:
            self.log_signal.emit(f"♻️ Tentando limpar {len(cache_failed_ids)} mensagens restantes no cache final...")
            flush_cache()

        if not cache_failed_ids:
            self.log_signal.emit("✅ Todas as mensagens foram deletadas com sucesso!")
        else:
            self.log_signal.emit(f"⚠️ Ainda restaram {len(cache_failed_ids)} mensagens que não foi possível deletar.")

        self.log_signal.emit(f"🔚 Fim. Total de {total_deleted} mensagens deletadas.")

