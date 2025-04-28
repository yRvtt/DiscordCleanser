# DiscordCleanser - Interface gráfica
# Desenvolvido por yrvt

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton,
    QTextEdit, QMessageBox, QApplication, QHBoxLayout
)
from PyQt5.QtGui import QFont, QIcon, QPalette, QColor
from PyQt5.QtCore import Qt
from worker import DeletionWorker
from about import AboutWindow
from dm_tools import open_all_dms, close_all_dms, clear_all_dms


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DiscordCleanser • Feito por yrvt")
        self.setFixedSize(600, 640)
        self.setWindowIcon(QIcon("icon.ico"))
        self.set_dark_theme()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()
        font = QFont("Segoe UI", 10)
        self.setFont(font)

        # --- Token com botão de visibilidade ---
        token_layout = QHBoxLayout()
        self.token_input = self._styled_input("Seu Token do Discord")
        self.token_input.setEchoMode(QLineEdit.Password)  # Oculta por padrão

        self.toggle_token_button = QPushButton("👁")
        self.toggle_token_button.setFixedWidth(40)
        self.toggle_token_button.setCheckable(True)
        self.toggle_token_button.setStyleSheet(self._button_style())
        self.toggle_token_button.clicked.connect(self.toggle_token_visibility)

        token_layout.addWidget(self.token_input)
        token_layout.addWidget(self.toggle_token_button)

        layout.addWidget(self._styled_label("🔑 Token:"))
        layout.addLayout(token_layout)

        # Canal
        self.channel_input = self._styled_input("ID do Canal")
        layout.addWidget(self._styled_label("📢 ID do Canal:"))
        layout.addWidget(self.channel_input)

        # Palavra-chave
        self.keyword_input = self._styled_input("Filtrar por palavra (opcional)")
        layout.addWidget(self._styled_label("🧩 Palavra-chave (opcional):"))
        layout.addWidget(self.keyword_input)

        # Botão: Iniciar limpeza
        self.start_button = QPushButton("🧹 Iniciar Limpeza de Mensagens")
        self.start_button.clicked.connect(self.start_deletion)
        self.start_button.setStyleSheet(self._button_style())
        layout.addWidget(self.start_button)

        # Ações em DMs
        dm_buttons = QHBoxLayout()

        self.open_dm_button = QPushButton("🔓 Abrir DMs")
        self.open_dm_button.clicked.connect(self.open_dms)
        self.open_dm_button.setStyleSheet(self._button_style())

        self.close_dm_button = QPushButton("🔒 Fechar DMs")
        self.close_dm_button.clicked.connect(self.close_dms)
        self.close_dm_button.setStyleSheet(self._button_style())

        self.clear_dm_button = QPushButton("🧼 Clear All")
        self.clear_dm_button.clicked.connect(self.clear_all_dms)
        self.clear_dm_button.setStyleSheet(self._button_style())

        dm_buttons.addWidget(self.open_dm_button)
        dm_buttons.addWidget(self.close_dm_button)
        dm_buttons.addWidget(self.clear_dm_button)
        layout.addLayout(dm_buttons)

        # Logs
        layout.addWidget(self._styled_label("📋 Log de Ação:"))
        self.log_box = QTextEdit()
        self.log_box.setReadOnly(True)
        self.log_box.setStyleSheet("background-color: #1e1e1e; color: white; border: 1px solid #444;")
        layout.addWidget(self.log_box)

        # Créditos
        credit_layout = QHBoxLayout()
        credit_layout.addStretch()
        credit_button = QPushButton("💜 Feito por yrvt")
        credit_button.clicked.connect(self.open_about)
        credit_button.setStyleSheet(self._button_style())
        credit_layout.addWidget(credit_button)
        layout.addLayout(credit_layout)

        self.setLayout(layout)

    def _styled_label(self, text):
        label = QLabel(text)
        label.setStyleSheet("color: rgb(170, 85, 255); font-weight: bold;")
        return label

    def _styled_input(self, placeholder):
        input_field = QLineEdit()
        input_field.setPlaceholderText(placeholder)
        input_field.setStyleSheet("""
            QLineEdit {
                background-color: #2e2e2e;
                color: white;
                border: 1px solid #555;
                padding: 5px;
            }
            QLineEdit:focus {
                border: 1px solid rgb(170, 85, 255);
            }
        """)
        return input_field

    def _button_style(self):
        return """
            QPushButton {
                background-color: #2d2d2d;
                color: rgb(170, 85, 255);
                border: 1px solid #444;
                padding: 6px 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3a3a3a;
            }
        """

    def toggle_token_visibility(self):
        if self.toggle_token_button.isChecked():
            self.token_input.setEchoMode(QLineEdit.Normal)
            self.toggle_token_button.setText("🙈")
        else:
            self.token_input.setEchoMode(QLineEdit.Password)
            self.toggle_token_button.setText("👁")

    def start_deletion(self):
        token = self.token_input.text().strip()
        channel_id = self.channel_input.text().strip()
        keyword = self.keyword_input.text().strip()

        if not token or not channel_id:
            QMessageBox.warning(self, "Erro", "Token e ID do canal são obrigatórios.")
            return

        self.log("🚀 Iniciando limpeza...")
        self.worker = DeletionWorker(token, channel_id, keyword)
        self.worker.log_signal.connect(self.log)
        self.worker.start()

    def open_dms(self):
        token = self.token_input.text().strip()
        if not token:
            QMessageBox.warning(self, "Erro", "Insira seu token para abrir DMs.")
            return
        self.log("🔓 Abrindo DMs com todos os amigos...")
        open_all_dms(token, self.log)

    def close_dms(self):
        token = self.token_input.text().strip()
        if not token:
            QMessageBox.warning(self, "Erro", "Insira seu token para fechar DMs.")
            return
        self.log("🔒 Fechando todas as DMs...")
        close_all_dms(token, self.log)

    def clear_all_dms(self):
        token = self.token_input.text().strip()
        if not token:
            QMessageBox.warning(self, "Erro", "Insira seu token para limpar DMs.")
            return
        self.log("🧼 Limpando e fechando todas as DMs...")
        clear_all_dms(token, self.log)

    def log(self, message):
        self.log_box.append(message)
        QApplication.processEvents()

    def open_about(self):
        self.about_window = AboutWindow()
        self.about_window.show()

    def set_dark_theme(self):
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor(30, 30, 30))
        palette.setColor(QPalette.WindowText, QColor(200, 200, 255))
        palette.setColor(QPalette.Base, QColor(20, 20, 20))
        palette.setColor(QPalette.Text, QColor(220, 220, 255))
        palette.setColor(QPalette.Button, QColor(40, 40, 40))
        palette.setColor(QPalette.ButtonText, QColor(170, 85, 255))
        palette.setColor(QPalette.Highlight, QColor(130, 90, 255))
        palette.setColor(QPalette.HighlightedText, Qt.white)
        self.setPalette(palette)
