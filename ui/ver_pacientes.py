# ui/ver_pacientes.py
from PySide6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QTableWidget,
    QTableWidgetItem, QMessageBox, QPushButton, QHBoxLayout
)
from PySide6.QtCore import Qt, QTimer

from db.conexion import crear_conexion
from db.serial_reader import SerialTemperatureReader


class VerPacientes(QWidget):
    def __init__(self, medico):
        super().__init__()
        self.medico = medico
        self.setWindowTitle("Lista de Pacientes")
        self.setFixedSize(700, 450)

        self.reader = None  # <- lector del ESP32

        # ---- Widgets ----
        self.label_titulo = QLabel(f"Pacientes del Dr(a). {self.medico['nombre']}")
        self.label_titulo.setAlignment(Qt.AlignCenter)
        self.label_titulo.setStyleSheet("font-size:17px; font-weight:bold;")

        # Botones ESP32
        self.btn_iniciar = QPushButton("📡 Leer temp. desde ESP32")
        self.btn_detener = QPushButton("✖ Detener lectura")
        self.btn_detener.setEnabled(False)

        # Tabla
        self.tabla = QTableWidget()
        self.tabla.setColumnCount(6)
        self.tabla.setHorizontalHeaderLabels([
            "ID", "Nombre", "Edad", "Temp. Actual (°C)", "Promedio (°C)", "Estado"
        ])
        self.tabla.horizontalHeader().setStretchLastSection(True)
        self.tabla.setEditTriggers(QTableWidget.NoEditTriggers)

        # ---- Layout ----
        botones_layout = QHBoxLayout()
        botones_layout.addWidget(self.btn_iniciar)
        botones_layout.addWidget(self.btn_detener)

        layout = QVBoxLayout()
        layout.addWidget(self.label_titulo)
        layout.addLayout(botones_layout)
        layout.addWidget(self.tabla)
        self.setLayout(layout)

        # ---- Conectar botones ----
        self.btn_iniciar.clicked.connect(self.iniciar_lectura)
        self.btn_detener.clicked.connect(self.detener_lectura)

        # ---- Refrescado automático de la tabla ----
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.cargar_pacientes)
        self.timer.start(2000)  # refresca cada 2s

        # ---- Cargar datos iniciales ----
        self.cargar_pacientes()

    # ----------------------------------------------------------------------

    def iniciar_lectura(self):
        """Inicia lectura del ESP32 para el primer paciente de la lista."""
        if self.tabla.rowCount() == 0:
            QMessageBox.warning(self, "Sin pacientes",
                                "No hay pacientes registrados para leer temperatura.")
            return

        fila = self.tabla.currentRow()
        if fila == -1:
            QMessageBox.warning(self, "Seleccione un paciente",
                                "Debe seleccionar un paciente en la tabla.")
            return

        id_paciente = int(self.tabla.item(fila, 0).text())

        self.reader = SerialTemperatureReader(id_paciente)
        if self.reader.start():
            self.btn_iniciar.setEnabled(False)
            self.btn_detener.setEnabled(True)
            QMessageBox.information(self, "ESP32", "Lectura iniciada correctamente.")
        else:
            QMessageBox.critical(self, "Error", "No se pudo abrir el puerto serial.")

    # ----------------------------------------------------------------------

    def detener_lectura(self):
        """Detiene la lectura del ESP32."""
        if self.reader:
            self.reader.stop()

        self.btn_iniciar.setEnabled(True)
        self.btn_detener.setEnabled(False)
        QMessageBox.information(self, "ESP32", "Lectura detenida.")

    # ----------------------------------------------------------------------

    def cargar_pacientes(self):
        """Recarga la tabla con datos actualizados."""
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
