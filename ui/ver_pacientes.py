# ui/ver_pacientes.py
from PySide6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QTableWidget, QTableWidgetItem, QMessageBox
)
from PySide6.QtCore import Qt
from db.conexion import crear_conexion

class VerPacientes(QWidget):
    def __init__(self, medico):
        super().__init__()
        self.medico = medico
        self.setWindowTitle("Lista de Pacientes")
        self.setFixedSize(650, 400)

        # ---- Widgets ----
        self.label_titulo = QLabel(f"Pacientes del Dr(a). {self.medico['nombre']}")
        self.label_titulo.setAlignment(Qt.AlignCenter)
        self.label_titulo.setStyleSheet("font-size:17px; font-weight:bold;")

        self.tabla = QTableWidget()
        self.tabla.setColumnCount(6)
        self.tabla.setHorizontalHeaderLabels([
            "ID", "Nombre", "Edad", "Temperatura Actual (°C)", "Promedio (°C)", "Estado"
        ])
        self.tabla.horizontalHeader().setStretchLastSection(True)
        self.tabla.setEditTriggers(QTableWidget.NoEditTriggers)

        # ---- Layout ----
        layout = QVBoxLayout()
        layout.addWidget(self.label_titulo)
        layout.addWidget(self.tabla)
        self.setLayout(layout)

        # ---- Cargar datos ----
        self.cargar_pacientes()

    def cargar_pacientes(self):
        conn = crear_conexion()
        if not conn:
            QMessageBox.critical(self, "Error", "No se pudo conectar a la base de datos.")
            return

        try:
            cursor = conn.cursor(dictionary=True)
            query = """
                SELECT 
                    p.id_paciente, p.nombre, p.edad,
                    (SELECT temperatura FROM registro_temperatura 
                        WHERE id_paciente = p.id_paciente 
                        ORDER BY fecha_hora DESC LIMIT 1) AS temp_actual,
                    (SELECT ROUND(AVG(temperatura),2) FROM registro_temperatura 
                        WHERE id_paciente = p.id_paciente) AS temp_promedio,
                    (SELECT estado FROM registro_temperatura 
                        WHERE id_paciente = p.id_paciente 
                        ORDER BY fecha_hora DESC LIMIT 1) AS estado
                FROM paciente p
                WHERE p.id_medico = %s
                ORDER BY p.nombre ASC;
            """
            cursor.execute(query, (self.medico["id_medico"],))
            resultados = cursor.fetchall()

            self.tabla.setRowCount(len(resultados))
            for i, row in enumerate(resultados):
                self.tabla.setItem(i, 0, QTableWidgetItem(str(row["id_paciente"])))
                self.tabla.setItem(i, 1, QTableWidgetItem(row["nombre"]))
                self.tabla.setItem(i, 2, QTableWidgetItem(str(row["edad"])))
                self.tabla.setItem(i, 3, QTableWidgetItem(str(row["temp_actual"]) if row["temp_actual"] else "-"))
                self.tabla.setItem(i, 4, QTableWidgetItem(str(row["temp_promedio"]) if row["temp_promedio"] else "-"))
                self.tabla.setItem(i, 5, QTableWidgetItem(row["estado"] if row["estado"] else "Sin registro"))
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo cargar la lista de pacientes:\n{e}")
        finally:
            conn.close()
