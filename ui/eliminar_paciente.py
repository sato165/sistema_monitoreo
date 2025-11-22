# ui/eliminar_paciente.py

from PySide6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QComboBox, QMessageBox
)
from PySide6.QtCore import Qt
from db.conexion import crear_conexion

class EliminarPaciente(QWidget):
    def __init__(self, medico):
        super().__init__()
        self.medico = medico

        self.setWindowTitle("Eliminar Paciente")
        self.setFixedSize(350, 200)

        # --- Widgets ---
        self.label = QLabel("Seleccione un paciente para eliminar:")
        self.combo_pacientes = QComboBox()
        self.btn_eliminar = QPushButton("Eliminar")
        self.btn_eliminar.clicked.connect(self.eliminar)

        # Layout
        layout = QVBoxLayout()
        layout.addWidget(self.label)
        layout.addWidget(self.combo_pacientes)
        layout.addWidget(self.btn_eliminar)
        layout.addStretch()
        self.setLayout(layout)

        # Cargar pacientes
        self.cargar_pacientes()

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

    def eliminar(self):
        id_paciente = self.combo_pacientes.currentData()

        if id_paciente is None:
            QMessageBox.warning(self, "Error", "No hay pacientes para eliminar.")
            return

        confirm = QMessageBox.question(
            self,
            "Confirmar eliminación",
            "¿Está seguro de eliminar este paciente?\nEsta acción no se puede deshacer.",
            QMessageBox.Yes | QMessageBox.No
        )

        if confirm == QMessageBox.No:
            return

        conn = crear_conexion()
        cursor = conn.cursor()

        try:
            cursor.execute("DELETE FROM paciente WHERE id_paciente = %s", (id_paciente,))
            conn.commit()
            QMessageBox.information(self, "Éxito", "Paciente eliminado correctamente.")
            self.cargar_pacientes()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
        finally:
            conn.close()
