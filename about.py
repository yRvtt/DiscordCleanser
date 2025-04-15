# about.py - Janela Sobre com estilo profissional
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QTextBrowser
from PyQt5.QtGui import QPalette, QColor, QFont
from PyQt5.QtCore import Qt


class AboutWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("💜 Sobre o DiscordCleanser")
        self.setFixedSize(520, 360)
        self.set_dark_theme()

        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)

        title = QLabel("💜 <b>DiscordCleanser</b> — Limpeza de Mensagens")
        title.setFont(QFont("Segoe UI", 12, QFont.Bold))
        title.setStyleSheet("color: rgb(170, 85, 255);")
        title.setAlignment(Qt.AlignCenter)

        browser = QTextBrowser()
        browser.setOpenExternalLinks(True)
        browser.setStyleSheet("""
            QTextBrowser {
                background-color: #1c1c1c;
                color: #ffffff;
                border: 1px solid rgb(170, 85, 255);
                padding: 12px;
                font-size: 10.5pt;
            }
            a {
                color: rgb(170, 85, 255);
                text-decoration: none;
            }
            a:hover {
                text-decoration: underline;
            }
        """)

        # HTML com melhor layout
        browser.setHtml("""
        <p><b>📌 Funções principais:</b></p>
        <ul>
            <li>🔒 Apaga apenas suas mensagens</li>
            <li>🎯 Interface leve e moderna</li>
            <li>🌙 Tema escuro com destaques roxos</li>
            <li>🔁 Atualização em tempo real dos logs</li>
        </ul>
        <p><b>👨‍💻 Desenvolvido por:</b> <br> <a href='https://github.com/RevoltadoxDK'>https://github.com/RevoltadoxDK</a></p>
        <p style="margin-top: 20px;"><i>Disponível como .EXE e código-fonte aberto no GitHub</i></p>
        """)

        layout.addWidget(title)
        layout.addWidget(browser)
        self.setLayout(layout)

    def set_dark_theme(self):
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor(25, 25, 25))
        palette.setColor(QPalette.WindowText, Qt.white)
        self.setPalette(palette)
