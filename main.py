# DiscordCleanser - Limpeza de mensagens em massa no Discord
# Desenvolvido por yrvt - https://github.com/RevoltadoxDK

import sys
from PyQt5.QtWidgets import QApplication
from gui import MainWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
