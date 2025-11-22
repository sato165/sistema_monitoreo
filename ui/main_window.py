# ui/main_window.py
from PySide6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QMessageBox
)
from PySide6.QtCore import Qt

from ui.agregar_paciente import AgregarPaciente
from ui.ver_pacientes import VerPacientes
from ui.eliminar_paciente import EliminarPaciente
from ui.anotaciones_medicas import AnotacionesMedicas
from ui.registro_temperatura import RegistroTemperatura


class MainWindow(QWidget):
    def __init__(self, medico):
        super().__init__()
        self.medico = medico
        self.setWindowTitle(f"Panel del Médico - {self.medico['nombre']}")
        self.setFixedSize(400, 300)

        # --- Widgets ---
        self.label_bienvenida = QLabel(f"Bienvenido, Dr(a). {self.medico['nombre']}")
        self.label_bienvenida.setAlignment(Qt.AlignCenter)
        self.label_bienvenida.setStyleSheet("font-size:16px; font-weight:bold;")

        self.btn_agregar = QPushButton("➕ Agregar Paciente")
        self.btn_ver = QPushButton("👁️ Ver Pacientes")
        self.btn_anotaciones = QPushButton("📝 Anotaciones Médicas")
        self.btn_temp = QPushButton("🌡️ Registro Temperatura")
        self.btn_eliminar = QPushButton("❌ Eliminar Paciente")
        self.btn_salir = QPushButton("Cerrar Sesión")

        # --- Layout ---
        layout = QVBoxLayout()
        layout.addWidget(self.label_bienvenida)
        layout.addWidget(self.btn_agregar)
        layout.addWidget(self.btn_ver)
        layout.addWidget(self.btn_anotaciones)
        layout.addWidget(self.btn_temp)
        layout.addWidget(self.btn_eliminar)
        layout.addWidget(self.btn_salir)
        layout.setSpacing(15)
        self.setLayout(layout)

        # --- Conexiones ---
        self.btn_salir.clicked.connect(self.cerrar_sesion)
        self.btn_agregar.clicked.connect(self.abrir_agregar_paciente)
        self.btn_ver.clicked.connect(self.abrir_ver_pacientes)
        self.btn_anotaciones.clicked.connect(self.abrir_anotaciones)
        self.btn_temp.clicked.connect(self.abrir_temperaturas)
        self.btn_eliminar.clicked.connect(self.abrir_eliminar_paciente)
        


    def cerrar_sesion(self):
        QMessageBox.information(self, "Sesión cerrada", "Has cerrado sesión correctamente.")
        self.close()

    def no_disponible(self):
        QMessageBox.information(self, "Opción", "Esta función se habilitará en el siguiente paso.")

    def abrir_agregar_paciente(self):
        self.form_paciente = AgregarPaciente(self.medico)
        self.form_paciente.show()
    
    def abrir_ver_pacientes(self):
        self.ventana_ver = VerPacientes(self.medico)
        self.ventana_ver.show()

    def abrir_eliminar_paciente(self):
        self.ventana_eliminar = EliminarPaciente(self.medico)
        self.ventana_eliminar.show()

    def abrir_anotaciones(self):
        self.win_anotaciones = AnotacionesMedicas(self.medico)
        self.win_anotaciones.show()

    def abrir_temperaturas(self):
        self.win_temp = RegistroTemperatura(self.medico)
        self.win_temp.show()
