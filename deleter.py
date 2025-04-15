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

    while True:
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

            del_url = f"{base_url}/{msg['id']}"
            del_res = requests.delete(del_url, headers=headers)

            if del_res.status_code == 204:
                total_deleted += 1
                log_func(f"✅ Mensagem {msg['id']} deletada.")
            elif del_res.status_code == 429:
                retry_after = del_res.json().get("retry_after", 5)
                log_func(f"⏳ Rate limit. Aguardando {retry_after:.1f} segundos...")
                time.sleep(retry_after)
            elif del_res.status_code == 403:
                log_func(f"🚫 Sem permissão para deletar {msg['id']}")
            else:
                log_func(f"❌ Erro ao deletar {msg['id']}: {del_res.status_code}")

        time.sleep(1.5)  # Evita spam excessivo

    log_func(f"🔚 Concluído. {total_deleted} mensagens deletadas.")
