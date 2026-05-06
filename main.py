import sys
import os
import json
import requests
import time
import threading
import struct
import websocket
import base64
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QLineEdit, QPushButton, QTextEdit, QFrame, QStackedWidget,
    QScrollArea, QMessageBox, QGraphicsDropShadowEffect, QCheckBox,
    QListWidget, QListWidgetItem, QInputDialog, QGridLayout, QProgressBar,
    QFileDialog, QGraphicsOpacityEffect
)
from PyQt5.QtGui import QFont, QIcon, QColor, QPixmap, QCursor, QLinearGradient, QBrush, QPalette, QPainter, QPen
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QPropertyAnimation, QEasingCurve, QSize, QRect, QTimer, QPoint

# --- CONFIGURAÇÃO ---
CONFIG_FILE = "config.json"
VERSION = "v2"
APP_NAME = "DiscordCleanser"
DEFAULT_CLIENT_ID = "1501461411963080796"

class ConfigManager:
    @staticmethod
    def load():
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r") as f:
                    data = json.load(f)
                    if "tokens" not in data: data["tokens"] = []
                    if "client_id" not in data: data["client_id"] = DEFAULT_CLIENT_ID
                    if "delay" not in data: data["delay"] = 0.4
                    return data
            except: pass
        return {"tokens": [], "token": "", "client_id": DEFAULT_CLIENT_ID, "delay": 0.4}

    @staticmethod
    def save(data):
        with open(CONFIG_FILE, "w") as f:
            json.dump(data, f, indent=4)

# --- GATEWAY & RPC ---
class DiscordGateway(threading.Thread):
    def __init__(self, token, log_func=None):
        super().__init__()
        self.token, self.log_func = token, log_func
        self.running = True

    def run(self):
        try:
            ws = websocket.WebSocket()
            ws.connect("wss://gateway.discord.gg/?v=9&encoding=json")
            ws.send(json.dumps({"op": 2, "d": {"token": self.token, "properties": {"$os": "windows", "$browser": "Discord", "$device": "pc"}, "presence": {"activities": [{"name": APP_NAME, "type": 0, "state": VERSION}], "status": "online", "afk": False}}}))
            def hb(interval):
                while self.running:
                    time.sleep(interval / 1000)
                    try: ws.send(json.dumps({"op": 1, "d": None}))
                    except: break
            while self.running:
                res = json.loads(ws.recv())
                if res.get("op") == 10:
                    threading.Thread(target=hb, args=(res["d"]["heartbeat_interval"],), daemon=True).start()
        except: pass

class DiscordRPC:
    def __init__(self, client_id):
        self.client_id, self.ipc_path, self.handle = client_id, r"\\.\pipe\discord-ipc-0", None
    def connect(self):
        try:
            self.handle = open(self.ipc_path, "r+b", buffering=0)
            p = json.dumps({"v": 1, "client_id": self.client_id}).encode("utf-8")
            self.handle.write(struct.pack("<II", 0, len(p)) + p); return True
        except: return False
    def set_activity(self):
        act = {"details": "🛡️ Otimizando a Conta", "state": VERSION, "assets": {"large_image": "logo"}, "buttons": [{"label": "⭐ GitHub", "url": "https://github.com/RevoltadoxDK/DiscordCleanser"}], "timestamps": {"start": int(time.time())}}
        p = json.dumps({"cmd": "SET_ACTIVITY", "args": {"pid": os.getpid(), "activity": act}, "nonce": str(time.time())}).encode("utf-8")
        try: self.handle.write(struct.pack("<II", 1, len(p)) + p)
        except: pass

# --- WORKER PARA AÇÕES ---
class ActionWorker(QThread):
    log_signal = pyqtSignal(str)
    def __init__(self, action, token, params):
        super().__init__()
        self.action, self.token, self.params = action, token, params
        self.headers = {"Authorization": self.token, "Content-Type": "application/json"}
        self.base = "https://discord.com/api/v9"
        self.delay = float(params.get("delay", 0.4))

    def run(self):
        try:
            if self.action == "profile":
                data = {}
                if self.params.get("username"): data["username"] = self.params["username"]
                if self.params.get("bio"): data["bio"] = self.params["bio"]
                if self.params.get("avatar") and os.path.exists(self.params["avatar"]):
                    with open(self.params["avatar"], "rb") as f:
                        b64 = base64.b64encode(f.read()).decode()
                        data["avatar"] = f"data:image/png;base64,{b64}"
                r = requests.patch(f"{self.base}/users/@me", headers=self.headers, json=data)
                self.log_signal.emit("✅ Perfil atualizado!" if r.status_code == 200 else f"❌ Erro: {r.text}")
            elif self.action == "nuke":
                gid, name, msg = self.params.get("guild_id"), self.params.get("name", "cleansed"), self.params.get("message", "v2")
                chs = requests.get(f"{self.base}/guilds/{gid}/channels", headers=self.headers).json()
                for c in chs:
                    requests.delete(f"{self.base}/channels/{c['id']}", headers=self.headers)
                    self.log_signal.emit(f"🗑️ Deletado: {c['name']}"); time.sleep(self.delay)
                for i in range(20):
                    r = requests.post(f"{self.base}/guilds/{gid}/channels", headers=self.headers, json={"name": name, "type": 0})
                    if r.status_code == 201:
                        cid = r.json()["id"]; self.log_signal.emit(f"🆕 Criado: {name} ({i+1})")
                        threading.Thread(target=lambda: [requests.post(f"{self.base}/channels/{cid}/messages", headers=self.headers, json={"content": msg}) for _ in range(3)], daemon=True).start()
                    time.sleep(self.delay)
            elif self.action == "delete":
                ch = self.params.get("channel_id")
                u_id = requests.get(f"{self.base}/users/@me", headers=self.headers).json()["id"]
                last_id = None
                while True:
                    url = f"{self.base}/channels/{ch}/messages?limit=100" + (f"&before={last_id}" if last_id else "")
                    res = requests.get(url, headers=self.headers).json()
                    if not res: break
                    for m in res:
                        last_id = m["id"]
                        if m["author"]["id"] == u_id:
                            r = requests.delete(f"{self.base}/channels/{ch}/messages/{m['id']}", headers=self.headers)
                            if r.status_code == 204: self.log_signal.emit(f"✅ Deletada: {m['id']}")
                            elif r.status_code == 429: time.sleep(r.json().get("retry_after", 1))
                            time.sleep(self.delay)
            elif self.action == "unfriend":
                rels = requests.get(f"{self.base}/users/@me/relationships", headers=self.headers).json()
                for rel in rels:
                    requests.delete(f"{self.base}/users/@me/relationships/{rel['id']}", headers=self.headers)
                    self.log_signal.emit(f"💔 Removido: {rel['user']['username']}"); time.sleep(self.delay)
            elif self.action == "leave":
                guilds = requests.get(f"{self.base}/users/@me/guilds", headers=self.headers).json()
                for g in guilds:
                    requests.delete(f"{self.base}/users/@me/guilds/{g['id']}", headers=self.headers)
                    self.log_signal.emit(f"🚪 Saiu de: {g['name']}"); time.sleep(self.delay)
            elif self.action == "clone":
                src, dst = self.params.get("src"), self.params.get("dst")
                chs = requests.get(f"{self.base}/guilds/{src}/channels", headers=self.headers).json()
                for c in chs:
                    requests.post(f"{self.base}/guilds/{dst}/channels", headers=self.headers, json={"name": c["name"], "type": c["type"]})
                    self.log_signal.emit(f"👯 Clonado: {c['name']}"); time.sleep(self.delay)
            elif self.action == "ban_all":
                gid = self.params.get("guild_id")
                mems = requests.get(f"{self.base}/guilds/{gid}/members?limit=1000", headers=self.headers).json()
                for m in mems:
                    requests.put(f"{self.base}/guilds/{gid}/bans/{m['user']['id']}", headers=self.headers, json={"reason": "Reset"})
                    self.log_signal.emit(f"🔨 Banido: {m['user']['username']}"); time.sleep(self.delay)
        except Exception as e: self.log_signal.emit(f"❌ Erro: {e}")

# --- UI COMPONENTS ---
class ModernButton(QPushButton):
    def __init__(self, text, primary=False):
        super().__init__(text)
        self.primary = primary; self.setFixedHeight(45); self.setCursor(Qt.PointingHandCursor); self.apply_style()
    def apply_style(self, h=False):
        bg = "#5865f2" if self.primary else "#2b2d31"
        if h: bg = "#4752c4" if self.primary else "#35373c"
        self.setStyleSheet(f"QPushButton {{ background-color: {bg}; color: white; border: none; border-radius: 12px; font-weight: bold; font-size: 13px; }}")
    def enterEvent(self, e): self.apply_style(True)
    def leaveEvent(self, e): self.apply_style(False)

class ModernInput(QLineEdit):
    def __init__(self, ph):
        super().__init__(); self.setPlaceholderText(ph); self.setFixedHeight(45)
        self.setStyleSheet("QLineEdit { background: #1e1f22; color: #dcddde; border: 1px solid #1e1f22; border-radius: 12px; padding-left: 15px; } QLineEdit:focus { border: 1px solid #5865f2; }")

# --- MAIN WINDOW ---
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.config = ConfigManager.load()
        self.rpc = DiscordRPC(self.config["client_id"])
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setMinimumSize(1100, 750)
        
        # Definir ícone da janela se existir
        if os.path.exists("icon.ico"):
            self.setWindowIcon(QIcon("icon.ico"))
            
        self.container = QWidget(); self.container.setStyleSheet("background: #111214; border-radius: 20px; border: 1px solid #1e1f22;")
        self.setCentralWidget(self.container)
        self.main_layout = QVBoxLayout(self.container); self.main_layout.setContentsMargins(0,0,0,0)
        self.setup_ui()
        self.start_rpc(); self.start_presence()
        if self.config.get("token"): self.fetch_user(self.config["token"])

    def setup_ui(self):
        self.title_bar = QFrame(); self.title_bar.setFixedHeight(70)
        tb_l = QHBoxLayout(self.title_bar); tb_l.setContentsMargins(25,0,25,0)
        tb_l.addWidget(QLabel(f"🛡️ {APP_NAME.upper()} {VERSION}", styleSheet="color: white; font-weight: 900; font-size: 14px;"))
        tb_l.addStretch()
        btn_close = QPushButton("✕"); btn_close.clicked.connect(self.close)
        btn_close.setStyleSheet("color: #80848e; border: none; font-size: 20px;")
        tb_l.addWidget(btn_close); self.main_layout.addWidget(self.title_bar)
        body = QHBoxLayout(); self.main_layout.addLayout(body)
        self.sidebar = QFrame(); self.sidebar.setFixedWidth(240); self.sidebar.setStyleSheet("background-color: #0b0c0d;")
        side_l = QVBoxLayout(self.sidebar); side_l.setContentsMargins(15, 30, 15, 30); side_l.setSpacing(12)
        self.btns = []
        menus = [("🏠", "Home"), ("👤", "Perfil"), ("🧼", "Limpar"), ("⚡", "Gerenciar"), ("👯", "Clonagem"), ("⚙️", "Ajustes")]
        for ic, tx in menus:
            b = ModernButton(f"{ic}  {tx}"); b.setCheckable(True); b.clicked.connect(self.nav)
            side_l.addWidget(b); self.btns.append(b)
        self.btns[0].setChecked(True); side_l.addStretch(); body.addWidget(self.sidebar)
        self.stack = QStackedWidget(); body.addWidget(self.stack)
        self.stack.addWidget(self.p_dash())
        self.stack.addWidget(self.p_profile())
        self.stack.addWidget(self.p_clean())
        self.stack.addWidget(self.p_nuke())
        self.stack.addWidget(self.p_clone())
        self.stack.addWidget(self.p_set())
        self.footer = QFrame(); self.footer.setFixedHeight(50); self.footer.setStyleSheet("background: #090a0b; border-top: 1px solid #1e1f22; border-bottom-left-radius: 20px; border-bottom-right-radius: 20px;")
        foot_l = QHBoxLayout(self.footer); foot_l.setContentsMargins(20, 0, 20, 0)
        self.status_dot = QFrame(); self.status_dot.setFixedSize(10, 10); self.status_dot.setStyleSheet("background: #f04747; border-radius: 5px;")
        self.status_user = QLabel("Desconectado"); self.status_user.setStyleSheet("color: #80848e; font-weight: bold; font-size: 12px; margin-left: 5px;")
        foot_l.addWidget(self.status_dot); foot_l.addWidget(self.status_user); foot_l.addStretch()
        foot_l.addWidget(QLabel(f"<span style='color: #4f545c; font-size: 11px;'>{APP_NAME} {VERSION}</span>"))
        self.main_layout.addWidget(self.footer)

    def p_dash(self):
        w = QWidget(); l = QVBoxLayout(w); l.setContentsMargins(50,50,50,50)
        l.addWidget(QLabel("<h1 style='color: white; font-size: 32px;'>Platinum Panel</h1>"))
        self.log = QTextEdit(); self.log.setReadOnly(True); self.log.setStyleSheet("background: #0b0c0d; color: #b9bbbe; border: 1px solid #1e1f22; border-radius: 15px; padding: 20px;")
        l.addWidget(self.log); return w

    def p_profile(self):
        w = QWidget(); l = QVBoxLayout(w); l.setContentsMargins(50,50,50,50); l.setSpacing(15)
        l.addWidget(QLabel("<h1 style='color: white;'>Perfil</h1>"))
        self.pr_name = ModernInput("Novo Nome"); self.pr_bio = ModernInput("Nova Bio")
        self.pr_avatar = ModernInput("Foto (Clique)"); self.pr_avatar.mousePressEvent = lambda _: self.select_avatar()
        self.pr_status = ModernInput("Status"); l.addWidget(self.pr_name); l.addWidget(self.pr_bio); l.addWidget(self.pr_avatar); l.addWidget(self.pr_status)
        b = ModernButton("🔥 ATUALIZAR", True); b.clicked.connect(self.update_profile); l.addWidget(b); l.addStretch(); return w

    def select_avatar(self):
        p, _ = QFileDialog.getOpenFileName(self, "Foto", "", "Images (*.png *.jpg *.jpeg)")
        if p: self.pr_avatar.setText(p)

    def update_profile(self):
        tk = self.config.get("token")
        if not tk: return
        p = {"username": self.pr_name.text(), "bio": self.pr_bio.text(), "avatar": self.pr_avatar.text(), "delay": self.config["delay"]}
        self.w1 = ActionWorker("profile", tk, p); self.w1.log_signal.connect(self.log.append); self.w1.start()

    def p_nuke(self):
        w = QWidget(); l = QVBoxLayout(w); l.setContentsMargins(50,50,50,50); l.setSpacing(15)
        l.addWidget(QLabel("<h1 style='color: #5865f2;'>Gerenciamento</h1>"))
        self.n_guild = ModernInput("Server ID"); self.n_name = ModernInput("Canais Name"); self.n_msg = ModernInput("Flood Msg")
        l.addWidget(self.n_guild); l.addWidget(self.n_name); l.addWidget(self.n_msg)
        hb = QHBoxLayout(); b1 = ModernButton("🚀 RESET TOTAL", True); b1.clicked.connect(lambda: self.run("nuke")); b2 = ModernButton("🔨 LIMPAR MEMBROS"); b2.clicked.connect(lambda: self.run("ban_all"))
        hb.addWidget(b1); hb.addWidget(b2); l.addLayout(hb); l.addStretch(); return w

    def p_clone(self):
        w = QWidget(); l = QVBoxLayout(w); l.setContentsMargins(50,50,50,50); l.setSpacing(15)
        l.addWidget(QLabel("<h1 style='color: white;'>Clonagem</h1>"))
        self.c_src = ModernInput("Origem ID"); self.c_dst = ModernInput("Destino ID")
        l.addWidget(self.c_src); l.addWidget(self.c_dst); b = ModernButton("👯 CLONAR", True); b.clicked.connect(lambda: self.run("clone")); l.addWidget(b); l.addStretch(); return w

    def p_clean(self):
        w = QWidget(); l = QVBoxLayout(w); l.setContentsMargins(50,50,50,50); l.setSpacing(15)
        l.addWidget(QLabel("<h1 style='color: white;'>Limpeza</h1>"))
        self.i_ch = ModernInput("Channel ID")
        hb = QHBoxLayout(); b1 = ModernButton("🧼 LIMPAR CANAL", True); b1.clicked.connect(lambda: self.run("delete")); b2 = ModernButton("💔 UNFRIEND ALL"); b2.clicked.connect(lambda: self.run("unfriend"))
        hb.addWidget(b1); hb.addWidget(b2); l.addLayout(hb)
        hb2 = QHBoxLayout(); b3 = ModernButton("🚪 LEAVE ALL GUILDS"); b3.clicked.connect(lambda: self.run("leave")); b4 = ModernButton("🔒 FECHAR DMs"); b4.clicked.connect(lambda: self.run("clear_dms"))
        hb2.addWidget(b3); hb2.addWidget(b4); l.addLayout(hb2); l.addStretch(); return w

    def p_set(self):
        w = QWidget(); l = QVBoxLayout(w); l.setContentsMargins(50,50,50,50); l.setSpacing(15)
        l.addWidget(QLabel("<h1 style='color: white;'>Ajustes</h1>"))
        self.i_tk = ModernInput("Token"); self.i_tk.setEchoMode(QLineEdit.Password); self.i_delay = ModernInput("Delay"); self.i_delay.setText(str(self.config.get("delay", 0.4)))
        l.addWidget(self.i_tk); l.addWidget(self.i_delay); b = ModernButton("💾 SALVAR", True); b.clicked.connect(self.save); l.addWidget(b); l.addStretch(); return w

    def nav(self):
        b = self.sender(); [x.setChecked(False) for x in self.btns]; b.setChecked(True)
        idx = self.btns.index(b); self.stack.setCurrentIndex(idx); p = self.stack.currentWidget()
        self.a = QPropertyAnimation(p, b"pos"); self.a.setDuration(150); self.a.setStartValue(QPoint(5, 0)); self.a.setEndValue(QPoint(0, 0)); self.a.start()

    def run(self, act):
        tk = self.config.get("token")
        if not tk: return
        p = {"guild_id": self.n_guild.text(), "name": self.n_name.text(), "message": self.n_msg.text(), "src": self.c_src.text(), "dst": self.c_dst.text(), "channel_id": self.i_ch.text(), "delay": self.config["delay"]}
        self.worker = ActionWorker(act, tk, p); self.worker.log_signal.connect(self.log.append); self.worker.start()

    def fetch_user(self, token):
        def run():
            try:
                r = requests.get("https://discord.com/api/v9/users/@me", headers={"Authorization": token})
                if r.status_code == 200:
                    u = r.json(); self.status_user.setText(f"Conectado: {u['username']}"); self.status_dot.setStyleSheet("background: #43b581; border-radius: 5px;")
                else: self.status_user.setText("Token Inválido"); self.status_dot.setStyleSheet("background: #f04747; border-radius: 5px;")
            except: pass
        threading.Thread(target=run, daemon=True).start()

    def start_rpc(self):
        if self.rpc.connect(): self.rpc.set_activity()

    def start_presence(self):
        tk = self.config.get("token")
        if tk: DiscordGateway(tk).start()

    def save(self):
        self.config["token"], self.config["delay"] = self.i_tk.text().strip(), float(self.i_delay.text() or 0.4); ConfigManager.save(self.config); self.fetch_user(self.config["token"]); self.start_rpc(); self.start_presence(); QMessageBox.information(self, "Salvo", "Sucesso!")

    def mousePressEvent(self, e): self.old_pos = e.globalPos()
    def mouseMoveEvent(self, e):
        d = QPoint(e.globalPos() - self.old_pos); self.move(self.x() + d.x(), self.y() + d.y()); self.old_pos = e.globalPos()

if __name__ == "__main__":
    app = QApplication(sys.argv); window = MainWindow(); window.show(); sys.exit(app.exec_())
