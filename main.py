# main.py
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QPalette, QColor, QFont
from PySide6.QtCore import Qt
from ui.login_window import LoginWindow
import sys

if __name__ == "__main__":
    app = QApplication(sys.argv)

    # -------------------------
    # Tema hospitalario azul/blanco
    # -------------------------
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor("#f8fbff"))          # Fondo suave blanco-azulado
    palette.setColor(QPalette.WindowText, QColor("#002B5B"))      # Texto azul oscuro
    palette.setColor(QPalette.Base, QColor("#ffffff"))             # Fondo de campos
    palette.setColor(QPalette.AlternateBase, QColor("#f0f5fa"))    # Fondo alterno
    palette.setColor(QPalette.ToolTipBase, QColor("#ffffff"))
    palette.setColor(QPalette.ToolTipText, QColor("#002B5B"))
    palette.setColor(QPalette.Text, QColor("#002B5B"))
    palette.setColor(QPalette.Button, QColor("#0078D7"))           # Botones azules
    palette.setColor(QPalette.ButtonText, Qt.white)
    palette.setColor(QPalette.Highlight, QColor("#2B7FFF"))        # Azul acentuado
    palette.setColor(QPalette.HighlightedText, Qt.white)

    app.setPalette(palette)

    # -------------------------
    # 🧩 Fuente y estilo general (CSS global)
    # -------------------------
    app.setFont(QFont("Segoe UI", 10))
    app.setStyleSheet("""
        QWidget {
            background-color: #f8fbff;
            color: #002B5B;
            font-family: 'Segoe UI';
            font-size: 13px;
        }

        QLabel {
            font-weight: bold;
            color: #002B5B;
        }

        QLineEdit, QTextEdit, QComboBox {
            border: 1px solid #B0C4DE;
            border-radius: 6px;
            padding: 6px;
            background-color: #ffffff;
        }

        QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
            border: 1px solid #0078D7;
            background-color: #f0f8ff;
        }

        QPushButton {
            background-color: #0078D7;
            color: white;
            font-weight: bold;
            border: none;
            border-radius: 6px;
            padding: 7px;
        }

        QPushButton:hover {
            background-color: #005FA3;
        }

        QPushButton:pressed {
            background-color: #004C87;
        }

        QTableWidget {
            background-color: #ffffff;
            border: 1px solid #B0C4DE;
            border-radius: 6px;
            gridline-color: #B0C4DE;
        }

        QHeaderView::section {
            background-color: #0078D7;
            color: white;
            padding: 4px;
            border: none;
        }

        QMessageBox {
            background-color: #ffffff;
        }
    """)

    # -------------------------
    # 🚀 Iniciar ventana principal
    # -------------------------
    ventana = LoginWindow()
    ventana.show()

    sys.exit(app.exec())
