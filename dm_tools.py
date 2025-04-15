# dm_tools.py - Abrir, Fechar e Limpar DMs com amigos no Discord
# Desenvolvido por yrvt • github.com/RevoltadoxDK

import requests
import time


def open_all_dms(token, log_func):
    """
    Abre DMs com todos os amigos do usuário.
    """
    headers = {
        "Authorization": token,
        "Content-Type": "application/json"
    }

    try:
        res = requests.get("https://discord.com/api/v9/users/@me/relationships", headers=headers)
        if res.status_code != 200:
            log_func(f"⚠️ Erro ao buscar lista de amigos: {res.status_code}")
            return

        friends = [user for user in res.json() if user.get("type") == 1]
        log_func(f"👥 {len(friends)} amigos encontrados.")

        for friend in friends:
            payload = {"recipient_id": friend["id"]}
            r = requests.post("https://discord.com/api/v9/users/@me/channels", headers=headers, json=payload)
            if r.status_code == 200:
                log_func(f"✅ DM aberta com {friend['user']['username']}")
            elif r.status_code == 429:
                retry = r.json().get("retry_after", 5)
                log_func(f"⏳ Rate limit. Aguardando {retry:.1f}s...")
                time.sleep(retry)
            else:
                log_func(f"❌ Erro ao abrir DM com {friend['user']['username']}: {r.status_code}")

    except Exception as e:
        log_func(f"❌ Erro inesperado: {e}")


def close_all_dms(token, log_func):
    """
    Fecha (remove) todas as DMs abertas do usuário.
    """
    headers = {
        "Authorization": token,
        "Content-Type": "application/json"
    }

    try:
        res = requests.get("https://discord.com/api/v9/users/@me/channels", headers=headers)
        if res.status_code != 200:
            log_func(f"⚠️ Erro ao buscar canais de DM: {res.status_code}")
            return

        dms = [channel for channel in res.json() if channel["type"] == 1]

        for dm in dms:
            r = requests.delete(f"https://discord.com/api/v9/channels/{dm['id']}", headers=headers)
            if r.status_code == 200 or r.status_code == 204:
                recipient = dm.get("recipients", [{}])[0].get("username", "Desconhecido")
                log_func(f"🔒 DM com {recipient} fechada.")
            elif r.status_code == 429:
                retry = r.json().get("retry_after", 5)
                log_func(f"⏳ Rate limit. Aguardando {retry:.1f}s...")
                time.sleep(retry)
            else:
                log_func(f"❌ Erro ao fechar DM: {r.status_code}")

    except Exception as e:
        log_func(f"❌ Erro inesperado: {e}")


def clear_all_dms(token, log_func):
    """
    Para cada DM aberta:
    - Apaga todas as mensagens do usuário
    - Fecha a DM após a limpeza
    """
    headers = {
        "Authorization": token,
        "User-Agent": "DiscordBot (https://github.com/RevoltadoxDK/DiscordCleanser, v1)",
        "Content-Type": "application/json"
    }

    try:
        res = requests.get("https://discord.com/api/v9/users/@me/channels", headers=headers)
        if res.status_code != 200:
            log_func(f"⚠️ Erro ao buscar canais de DM: {res.status_code}")
            return

        dms = [channel for channel in res.json() if channel["type"] == 1]
        log_func(f"🧼 Limpando e fechando {len(dms)} DMs...")

        for dm in dms:
            channel_id = dm["id"]
            username = dm.get("recipients", [{}])[0].get("username", "Desconhecido")
            log_func(f"📨 Limpando DM com {username}...")

            last_message_id = None
            total_deleted = 0

            while True:
                url = f"https://discord.com/api/v9/channels/{channel_id}/messages?limit=100"
                if last_message_id:
                    url += f"&before={last_message_id}"

                r = requests.get(url, headers=headers)
                if r.status_code != 200:
                    break

                messages = r.json()
                if not messages:
                    break

                for msg in messages:
                    last_message_id = msg["id"]
                    if msg.get("author", {}).get("id") != get_user_id(token):
                        continue

                    del_url = f"https://discord.com/api/v9/channels/{channel_id}/messages/{msg['id']}"
                    del_res = requests.delete(del_url, headers=headers)

                    if del_res.status_code == 204:
                        total_deleted += 1
                        log_func(f"✅ {msg['id']} deletada.")
                    elif del_res.status_code == 429:
                        retry = del_res.json().get("retry_after", 5)
                        log_func(f"⏳ Rate limit. Aguardando {retry:.1f}s...")
                        time.sleep(retry)
                    elif del_res.status_code == 403:
                        continue
                    else:
                        log_func(f"❌ Erro ao deletar {msg['id']}: {del_res.status_code}")
                    time.sleep(0.4)

            log_func(f"🗑️ {total_deleted} mensagens apagadas em {username}.")
            # Fechar DM após limpeza
            close = requests.delete(f"https://discord.com/api/v9/channels/{channel_id}", headers=headers)
            if close.status_code in [200, 204]:
                log_func(f"🔒 DM com {username} fechada.")

    except Exception as e:
        log_func(f"❌ Erro inesperado: {e}")


def get_user_id(token):
    """
    Retorna o ID do usuário autenticado com o token.
    """
    try:
        res = requests.get("https://discord.com/api/v9/users/@me", headers={"Authorization": token})
        if res.status_code == 200:
            return res.json()["id"]
    except:
        pass
    return None
