# ui/login_window.py
from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QMessageBox
)
from PySide6.QtCore import Qt
from db.conexion import crear_conexion, verify_password

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Login Médico - Sistema de Monitoreo")
        self.setFixedSize(350, 220)

        # ---- Widgets ----
        self.label_titulo = QLabel("Iniciar Sesión")
        self.label_titulo.setAlignment(Qt.AlignCenter)
        self.label_titulo.setStyleSheet("font-size:18px; font-weight:bold;")

        self.input_usuario = QLineEdit()
        self.input_usuario.setPlaceholderText("Correo electrónico")

        self.input_password = QLineEdit()
        self.input_password.setPlaceholderText("Contraseña")
        self.input_password.setEchoMode(QLineEdit.Password)

        self.boton_login = QPushButton("Ingresar")
        self.boton_login.clicked.connect(self.verificar_login)

        # ---- Layout ----
        layout = QVBoxLayout()
        layout.addWidget(self.label_titulo)
        layout.addWidget(self.input_usuario)
        layout.addWidget(self.input_password)
        layout.addWidget(self.boton_login)
        layout.setSpacing(12)
        self.setLayout(layout)

    def verificar_login(self):
        correo = self.input_usuario.text().strip()
        password = self.input_password.text().strip()

        if not correo or not password:
            QMessageBox.warning(self, "Campos vacíos", "Por favor, ingrese correo y contraseña.")
            return

        conn = crear_conexion()
        if not conn:
            QMessageBox.critical(self, "Error", "No se pudo conectar a la base de datos.")
            return

        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM medico WHERE correo=%s", (correo,))
            medico = cursor.fetchone()

            if not medico:
                QMessageBox.warning(self, "Error", "Usuario no encontrado.")
                return

            if verify_password(medico["contraseña"], password):
                QMessageBox.information(self, "Bienvenido", f"Acceso concedido, Dr(a). {medico['nombre']}")
                self.hide()  # Oculta login
                self.abrir_panel_principal(medico)
            else:
                QMessageBox.critical(self, "Error", "Contraseña incorrecta.")
        except Exception as e:
            QMessageBox.critical(self, "Error inesperado", str(e))
        finally:
            conn.close()

    def abrir_panel_principal(self, medico):
        from ui.main_window import MainWindow
        self.panel = MainWindow(medico)
        self.panel.show()

