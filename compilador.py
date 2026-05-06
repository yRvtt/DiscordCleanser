import os
import subprocess
import sys

def compile():
    print("--- Iniciando compilacao do DiscordCleanser v2 ---")
    
    # Verificar se as dependencias necessarias estao instaladas
    dependencies = ["pyinstaller", "pywin32"]
    for dep in dependencies:
        try:
            if dep == "pyinstaller":
                import PyInstaller
            else:
                # pywin32 e chato de checar via import direto as vezes
                subprocess.check_output([sys.executable, "-m", "pip", "show", dep])
        except Exception:
            print(f"[-] {dep} nao encontrado. Instalando...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", dep])

    # Comando base do PyInstaller
    # Usando sys.executable -m PyInstaller para garantir que use o executavel correto
    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--onefile",
        "--noconsole",
        "--clean",
        "--name=DiscordCleanser_v2",
        "main.py"
    ]

    # Verificar se o icone existe e adicionar ao comando
    icon_path = "icon.ico"
    if os.path.exists(icon_path):
        print(f"[+] Icone '{icon_path}' encontrado! Aplicando...")
        cmd.append(f"--icon={icon_path}")
    else:
        print("[!] Icone 'icon.ico' nao encontrado. Usando padrao.")

    try:
        # Executar a compilacao
        print("[*] Executando PyInstaller (isso pode levar um minuto)...")
        subprocess.check_call(cmd)
        
        print("\n[+] Compilacao concluida com sucesso!")
        
        # Mover o executavel para a raiz
        exe_name = "DiscordCleanser_v2.exe"
        dist_path = os.path.join("dist", exe_name)
        
        if os.path.exists(dist_path):
            if os.path.exists(exe_name):
                os.remove(exe_name)
            os.rename(dist_path, exe_name)
            print(f"[+] O executavel '{exe_name}' foi movido para a pasta principal.")
        
        print("\n[*] Concluido. Voce ja pode usar o seu app!")
            
    except Exception as e:
        print(f"\n[!] Erro critico durante a compilacao: {e}")
        # Nao pausar com input() se estiver rodando em ambiente automatizado
        # mas aqui pode ser util para o usuario ver o erro se rodar manual

if __name__ == "__main__":
    compile()
