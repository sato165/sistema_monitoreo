# ui/agregar_paciente.py
from PySide6.QtWidgets import (
    QWidget, QLabel, QLineEdit, QTextEdit, QPushButton, QVBoxLayout, QHBoxLayout,
    QComboBox, QMessageBox
)
from PySide6.QtCore import Qt
from db.conexion import crear_conexion

class AgregarPaciente(QWidget):
    def __init__(self, medico):
        super().__init__()
        self.medico = medico
        self.setWindowTitle("Agregar Paciente")
        self.setFixedSize(400, 450)

        # --- Widgets ---
        self.label_titulo = QLabel("Registrar nuevo paciente")
        self.label_titulo.setAlignment(Qt.AlignCenter)
        self.label_titulo.setStyleSheet("font-size:17px; font-weight:bold;")

        self.input_nombre = QLineEdit()
        self.input_nombre.setPlaceholderText("Nombre completo")

        self.input_edad = QLineEdit()
        self.input_edad.setPlaceholderText("Edad")

        self.combo_genero = QComboBox()
        self.combo_genero.addItems(["Seleccionar", "M", "F", "Otro"])

        self.input_direccion = QLineEdit()
        self.input_direccion.setPlaceholderText("Dirección")

        self.input_telefono = QLineEdit()
        self.input_telefono.setPlaceholderText("Teléfono")

        self.input_enfermedad = QTextEdit()
        self.input_enfermedad.setPlaceholderText("Enfermedad base o condición del paciente")

        self.btn_guardar = QPushButton("Guardar")
        self.btn_guardar.clicked.connect(self.guardar_paciente)

        # --- Layout ---
        layout = QVBoxLayout()
        layout.addWidget(self.label_titulo)
        layout.addWidget(self.input_nombre)
        layout.addWidget(self.input_edad)
        layout.addWidget(self.combo_genero)
        layout.addWidget(self.input_direccion)
        layout.addWidget(self.input_telefono)
        layout.addWidget(self.input_enfermedad)
        layout.addWidget(self.btn_guardar)
        layout.addStretch()
        layout.setSpacing(10)
        self.setLayout(layout)

    def guardar_paciente(self):
        nombre = self.input_nombre.text().strip()
        edad = self.input_edad.text().strip()
        genero = self.combo_genero.currentText()
        direccion = self.input_direccion.text().strip()
        telefono = self.input_telefono.text().strip()
        enfermedad = self.input_enfermedad.toPlainText().strip()

        if not nombre or not edad or genero == "Seleccionar":
            QMessageBox.warning(self, "Campos requeridos", "Por favor, complete nombre, edad y género.")
            return

        try:
            edad = int(edad)
        except ValueError:
            QMessageBox.warning(self, "Edad inválida", "La edad debe ser un número entero.")
            return

        conn = crear_conexion()
        if not conn:
            QMessageBox.critical(self, "Error", "No se pudo conectar a la base de datos.")
            return

        try:
            cursor = conn.cursor()
            sql = """INSERT INTO paciente
                     (nombre, edad, genero, direccion, telefono, enfermedad_base, id_medico)
                     VALUES (%s,%s,%s,%s,%s,%s,%s)"""
            cursor.execute(sql, (nombre, edad, genero, direccion, telefono, enfermedad, self.medico["id_medico"]))
            conn.commit()
            QMessageBox.information(self, "Éxito", "Paciente agregado correctamente.")
            self.close()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo guardar el paciente:\n{e}")
        finally:
            conn.close()
