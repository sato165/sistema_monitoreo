# ui/registro_temperatura.py

from PySide6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QComboBox, QLineEdit, QMessageBox, QListWidget
)
from PySide6.QtCore import Qt
from db.conexion import crear_conexion


class RegistroTemperatura(QWidget):
    def __init__(self, medico):
        super().__init__()
        self.medico = medico

        self.setWindowTitle("Registro de Temperatura")
        self.setFixedSize(500, 450)

        # Widgets
        self.label_paciente = QLabel("Seleccione un paciente:")
        self.combo_pacientes = QComboBox()
        self.combo_pacientes.currentIndexChanged.connect(self.cargar_historial)

        self.label_historial = QLabel("Historial de temperaturas:")
        self.lista_historial = QListWidget()

        self.label_temp = QLabel("Registrar nueva temperatura (°C):")
        self.input_temp = QLineEdit()
        self.input_temp.setPlaceholderText("Ej: 36.5")

        self.btn_guardar = QPushButton("Guardar Temperatura")
        self.btn_guardar.clicked.connect(self.guardar_temperatura)

        layout = QVBoxLayout()
        layout.addWidget(self.label_paciente)
        layout.addWidget(self.combo_pacientes)
        layout.addWidget(self.label_historial)
        layout.addWidget(self.lista_historial)
        layout.addWidget(self.label_temp)
        layout.addWidget(self.input_temp)
        layout.addWidget(self.btn_guardar)
        self.setLayout(layout)

        self.cargar_pacientes()

    # -------------------------------
    # Cargar pacientes del médico
    # -------------------------------
    def cargar_pacientes(self):
        conn = crear_conexion()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT id_paciente, nombre
            FROM paciente
            WHERE id_medico = %s
        """, (self.medico["id_medico"],))

        pacientes = cursor.fetchall()
        conn.close()

        self.combo_pacientes.clear()
        for p in pacientes:
            self.combo_pacientes.addItem(f"{p['nombre']} (ID {p['id_paciente']})", p["id_paciente"])

        self.cargar_historial()

    # -------------------------------
    # Historial del paciente
    # -------------------------------
    def cargar_historial(self):
        self.lista_historial.clear()
        id_paciente = self.combo_pacientes.currentData()

        if id_paciente is None:
            return

        conn = crear_conexion()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT temperatura, fecha_hora, estado
            FROM registro_temperatura
            WHERE id_paciente = %s
            ORDER BY fecha_hora DESC
        """, (id_paciente,))

        registros = cursor.fetchall()
        conn.close()

        for r in registros:
            self.lista_historial.addItem(
                f"[{r['fecha_hora']}]  {r['temperatura']}°C  → {r['estado']}"
            )

    # -------------------------------
    # Guardar temperatura
    # -------------------------------
    def guardar_temperatura(self):
        temp_text = self.input_temp.text().strip()

        if not temp_text:
            QMessageBox.warning(self, "Error", "Debe ingresar una temperatura.")
            return

        try:
            temp = float(temp_text)
        except ValueError:
            QMessageBox.warning(self, "Error", "La temperatura debe ser un número válido.")
            return

        # Clasificación automática
        if temp < 35:
            estado = "Hipotermia"
        elif temp > 37.5:
            estado = "Fiebre"
        else:
            estado = "Normal"

        id_paciente = self.combo_pacientes.currentData()

        conn = crear_conexion()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO registro_temperatura (id_paciente, temperatura, estado)
                VALUES (%s, %s, %s)
            """, (id_paciente, temp, estado))

            conn.commit()
            QMessageBox.information(self, "Éxito", "Temperatura registrada exitosamente.")
            self.input_temp.clear()
            self.cargar_historial()

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
        finally:
            conn.close()
