from fastapi import FastAPI
import redis.asyncio as redis
import asyncio
import json
import aio_pika

app = FastAPI()

# Conexión Redis
r = redis.Redis(host="localhost", port=6379, decode_responses=True)

# Conexión RabbitMQ
RABBIT_URL = "amqp://guest:guest@localhost/"

async def enviar_evento(mensaje: str):
    connection = await aio_pika.connect_robust(RABBIT_URL)
    channel = await connection.channel()
    queue = await channel.declare_queue("citas")

    await channel.default_exchange.publish(
        aio_pika.Message(body=mensaje.encode()),
        routing_key=queue.name,
    )

    await connection.close()

@app.post("/crear_cita")
async def crear_cita(nombre_paciente: str, horario: str):

    # CONTROL DE CONCURRENCIA (SECCIÓN CRÍTICA)
    lock = await r.setnx(f"lock:{horario}", nombre_paciente)

    if not lock:
        return {"error": "Horario ocupado"}

    # Simulación de proceso lento
    await asyncio.sleep(1.5)

    # Guardar cita
    await r.set(f"cita:{horario}", nombre_paciente)

    # Enviar evento a RabbitMQ
    await enviar_evento(f"Cita creada: {nombre_paciente} - {horario}")

    return {
        "mensaje": "Cita creada",
        "horario": horario
    }