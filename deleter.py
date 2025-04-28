# DiscordCleanser - Módulo de exclusão de mensagens
# Desenvolvido por yrvt - https://github.com/RevoltadoxDK


import requests
import time

def delete_messages(token, channel_id, keyword, log_func):
    headers = {
        "Authorization": token,
        "User-Agent": "Mozilla/5.0"
    }

    base_url = f"https://discord.com/api/v9/channels/{channel_id}/messages"
    params = {"limit": 100}
    total_deleted = 0
    last_message_id = None
    cache_failed_ids = set()  # Para IDs que falharem

    def try_delete_message(msg_id):
        """Tenta deletar uma mensagem específica."""
        del_url = f"{base_url}/{msg_id}"
        response = requests.delete(del_url, headers=headers)
        return response

    def flush_cache():
        """Tenta esvaziar o cache de mensagens falhadas."""
        nonlocal cache_failed_ids, total_deleted
        while cache_failed_ids:
            for msg_id in list(cache_failed_ids):
                response = try_delete_message(msg_id)

                if response.status_code == 204:
                    total_deleted += 1
                    cache_failed_ids.remove(msg_id)
                    log_func(f"✅ Mensagem {msg_id} deletada no retry (cache).")
                elif response.status_code == 429:
                    retry_after = response.json().get("retry_after", 5)
                    log_func(f"⏳ Rate limit no retry (cache). Aguardando {retry_after:.1f} segundos...")
                    time.sleep(retry_after)
                elif response.status_code == 403:
                    cache_failed_ids.remove(msg_id)
                    log_func(f"🚫 Sem permissão para deletar {msg_id} (removido do cache)")
                else:
                    log_func(f"❌ Erro ao tentar deletar {msg_id} novamente: {response.status_code}")
                    # Mantém no cache para tentar depois

    # --- Começa a buscar e deletar ---
    while True:
        # Primeiro: limpa o cache se tiver IDs não deletados
        if cache_failed_ids:
            log_func(f"♻️ Limpando cache de {len(cache_failed_ids)} mensagens antes de continuar busca...")
            flush_cache()

        if last_message_id:
            params["before"] = last_message_id

        response = requests.get(base_url, headers=headers, params=params)

        if response.status_code != 200:
            log_func(f"⚠️ Erro ao buscar mensagens: {response.status_code}")
            break

        messages = response.json()

        if not messages:
            log_func("✅ Fim da busca. Nenhuma mensagem restante.")
            break

        for msg in messages:
            last_message_id = msg["id"]
            content = msg.get("content", "")

            if keyword and keyword.lower() not in content.lower():
                continue

            log_func(f"📝 {content.strip()[:80]}")  # Mostra início da mensagem

            response = try_delete_message(msg["id"])

            if response.status_code == 204:
                total_deleted += 1
                log_func(f"✅ Mensagem {msg['id']} deletada.")
            elif response.status_code == 429:
                retry_after = response.json().get("retry_after", 5)
                log_func(f"⏳ Rate limit. Aguardando {retry_after:.1f} segundos...")
                cache_failed_ids.add(msg["id"])
                time.sleep(retry_after)
            elif response.status_code == 403:
                log_func(f"🚫 Sem permissão para deletar {msg['id']}")
            else:
                log_func(f"❌ Erro ao deletar {msg['id']}: {response.status_code}")
                cache_failed_ids.add(msg["id"])

        # Antes de buscar mais mensagens, esvazia o cache
        flush_cache()

    # --- No final, tenta limpar cache mais uma vez ---
    if cache_failed_ids:
        log_func(f"♻️ Tentando limpar {len(cache_failed_ids)} mensagens restantes no cache final...")
        flush_cache()

    if not cache_failed_ids:
        log_func("✅ Todas as mensagens foram deletadas com sucesso!")
    else:
        log_func(f"⚠️ Restaram {len(cache_failed_ids)} mensagens que não foi possível deletar.")

    log_func(f"🔚 Concluído. {total_deleted} mensagens deletadas.")
