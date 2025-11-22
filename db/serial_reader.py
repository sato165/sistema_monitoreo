import serial
import threading
import time
from db.conexion import crear_conexion

# Ajusta este valor según aparezca en tu PC
PUERTO_SERIAL = "COM5"  # cambia COM5 → COM3 / COM4 / etc
BAUD_RATE = 115200

class SerialTemperatureReader:
    def __init__(self, id_paciente):
        self.id_paciente = id_paciente
        self.running = False
        self.thread = None
        self.serial_conn = None

    def start(self):
        """Inicia la lectura en segundo plano."""
        try:
            self.serial_conn = serial.Serial(PUERTO_SERIAL, BAUD_RATE, timeout=1)
            self.running = True
            self.thread = threading.Thread(target=self.read_loop, daemon=True)
            self.thread.start()
            return True
        except Exception as e:
            print("Error al abrir el puerto serial:", e)
            return False

    def stop(self):
        """Detiene la lectura."""
        self.running = False
        if self.serial_conn and self.serial_conn.is_open:
            self.serial_conn.close()

    def read_loop(self):
        """Lee valores continuamente y guarda en MySQL."""
        while self.running:
            try:
                if self.serial_conn.in_waiting > 0:
                    raw = self.serial_conn.readline().decode().strip()

                    # Filtrar errores del ESP32
                    if raw == "ERROR" or raw.startswith("ERROR"):
                        continue

                    temperatura = float(raw)

                    # Clasificación autómatica
                    if temperatura < 35.0:
                        estado = "Hipotermia"
                    elif temperatura > 37.5:
                        estado = "Fiebre"
                    else:
                        estado = "Normal"

                    conn = crear_conexion()
                    cursor = conn.cursor()

                    cursor.execute("""
                        INSERT INTO registro_temperatura (id_paciente, temperatura, estado)
                        VALUES (%s, %s, %s)
                    """, (self.id_paciente, temperatura, estado))

                    conn.commit()
                    conn.close()

                    print(f"[OK] {temperatura}°C guardada")
            except:
                continue

            time.sleep(0.2)
