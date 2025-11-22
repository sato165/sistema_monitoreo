# ui/anotaciones_medicas.py

from PySide6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QComboBox, QTextEdit, QMessageBox, QListWidget
)
from PySide6.QtCore import Qt
from db.conexion import crear_conexion


class AnotacionesMedicas(QWidget):
    def __init__(self, medico):
        super().__init__()
        self.medico = medico

        self.setWindowTitle("Anotaciones Médicas")
        self.setFixedSize(500, 450)

        # --- Widgets ---
        self.label_paciente = QLabel("Seleccione un paciente:")
        self.combo_pacientes = QComboBox()
        self.combo_pacientes.currentIndexChanged.connect(self.cargar_anotaciones)

        self.label_historial = QLabel("Historial de anotaciones:")
        self.lista_anotaciones = QListWidget()

        self.label_nueva = QLabel("Nueva anotación:")
        self.input_anotacion = QTextEdit()

        self.btn_guardar = QPushButton("Guardar Anotación")
        self.btn_guardar.clicked.connect(self.guardar_anotacion)

        # Layout
        layout = QVBoxLayout()
        layout.addWidget(self.label_paciente)
        layout.addWidget(self.combo_pacientes)
        layout.addWidget(self.label_historial)
        layout.addWidget(self.lista_anotaciones)
        layout.addWidget(self.label_nueva)
        layout.addWidget(self.input_anotacion)
        layout.addWidget(self.btn_guardar)

        self.setLayout(layout)

        # Cargar pacientes al iniciar
        self.cargar_pacientes()

    # -------------------------------------------
    # Cargar lista de pacientes
    # -------------------------------------------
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

        self.cargar_anotaciones()

    # -------------------------------------------
    # Cargar anotaciones del paciente
    # -------------------------------------------
    def cargar_anotaciones(self):
        self.lista_anotaciones.clear()

        id_paciente = self.combo_pacientes.currentData()
        if id_paciente is None:
            return

        conn = crear_conexion()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT observacion, fecha
            FROM anotaciones_medicas
            WHERE id_paciente = %s
            ORDER BY fecha DESC
        """, (id_paciente,))

        notas = cursor.fetchall()
        conn.close()

        for nota in notas:
            self.lista_anotaciones.addItem(f"[{nota['fecha']}] — {nota['observacion']}")

    # -------------------------------------------
    # Guardar nueva anotación
    # -------------------------------------------
    def guardar_anotacion(self):
        texto = self.input_anotacion.toPlainText().strip()
        id_paciente = self.combo_pacientes.currentData()

        if not texto:
            QMessageBox.warning(self, "Error", "La anotación no puede estar vacía.")
            return

        conn = crear_conexion()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO anotaciones_medicas (id_paciente, id_medico, observacion)
                VALUES (%s, %s, %s)
            """, (id_paciente, self.medico["id_medico"], texto))

            conn.commit()
            QMessageBox.information(self, "Éxito", "Anotación guardada correctamente.")

            self.input_anotacion.clear()
            self.cargar_anotaciones()

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
        finally:
            conn.close()
