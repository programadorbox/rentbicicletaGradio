#instalar gradio         pip install gradio 
import gradio as gr
from datetime import datetime

# Excepciones personalizadas
class BikeUnavailableError(Exception): pass
class InvalidReservationError(Exception): pass

# Clase Bike
class Bike:
    def __init__(self, modelo):
        self.modelo = modelo
        self.estado = "disponible"

    def cambiar_estado(self, nuevo_estado):
        if nuevo_estado not in ["disponible", "ocupado"]:
            raise ValueError("Estado inválido")
        self.estado = nuevo_estado

    def __str__(self):
        return f"{self.modelo} ({self.estado})"

# Clase Reservation
class Reservation:
    tarifa_por_hora = 10000

    def __init__(self, bike, cliente, inicio, fin):
        if inicio >= fin:
            raise InvalidReservationError("La fecha de inicio debe ser menor que la de fin.")
        if bike.estado != "disponible":
            raise BikeUnavailableError("La bicicleta no está disponible.")

        self.bike = bike
        self.cliente = cliente
        self.inicio = inicio
        self.fin = fin
        self.duracion = self._calcular_duracion()
        self.precio = self.duracion * self.tarifa_por_hora
        self.estado = "activa"
        self.bike.cambiar_estado("ocupado")

    def _calcular_duracion(self):
        duracion = (self.fin - self.inicio).total_seconds() / 3600
        return round(duracion)

    def finalizar(self):
        self.estado = "completada"
        self.bike.cambiar_estado("disponible")

    def __str__(self):
        precio = f"${self.precio:,.0f}".replace(",", ".")
        return f"{self.cliente} reservó por {self.duracion}h — Estado: {self.estado} — Total: {precio}"

# ---------- LÓGICA PRINCIPAL ----------
bici = Bike("MountainBike 3000")
reserva_actual = None

# Crear reserva
def reservar(cliente, fecha_inicio, hora_inicio, fecha_fin, hora_fin):
    global reserva_actual
    try:
        inicio = datetime.fromisoformat(f"{fecha_inicio}T{hora_inicio}")
        fin = datetime.fromisoformat(f"{fecha_fin}T{hora_fin}")
        reserva_actual = Reservation(bici, cliente, inicio, fin)
        return f"[✅] {reserva_actual}", str(bici)
    except Exception as e:
        return f"[❌] Error: {e}", str(bici)

# Finalizar reserva
def finalizar():
    if reserva_actual:
        reserva_actual.finalizar()
        return f"[🔔] Reserva finalizada correctamente.", str(bici)
    return "No hay ninguna reserva activa para finalizar.", str(bici)

# ---------- INTERFAZ GRADIO ----------
with gr.Blocks() as demo:
    gr.Markdown("# 🚲 BikeCity - Sistema de Reservas Web")

    with gr.Row():
        cliente = gr.Text(label="Nombre del cliente")

    with gr.Row():
        fecha_inicio = gr.Text(label="Fecha inicio (YYYY-MM-DD)")
        hora_inicio = gr.Text(label="Hora inicio (HH:MM)")
    with gr.Row():
        fecha_fin = gr.Text(label="Fecha fin (YYYY-MM-DD)")
        hora_fin = gr.Text(label="Hora fin (HH:MM)")

    reservar_btn = gr.Button("Reservar bicicleta")
    finalizar_btn = gr.Button("Finalizar reserva")

    salida = gr.Textbox(label="Resultado")
    estado_bici = gr.Textbox(label="Estado actual de la bicicleta")

    reservar_btn.click(
        reservar, 
        inputs=[cliente, fecha_inicio, hora_inicio, fecha_fin, hora_fin], 
        outputs=[salida, estado_bici]
    )
    finalizar_btn.click(finalizar, outputs=[salida, estado_bici])

demo.launch()
