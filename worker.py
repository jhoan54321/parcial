import aio_pika
import asyncio

RABBIT_URL = "amqp://guest:guest@localhost/"

async def notificar(mensaje):
    await asyncio.sleep(1)
    print(f"Notificación enviada: {mensaje}")

async def guardar_log(mensaje):
    await asyncio.sleep(1)
    print(f"Log registrado: {mensaje}")

async def procesar_mensaje(message: aio_pika.IncomingMessage):
    async with message.process():
        contenido = message.body.decode()
        print(f"Evento recibido: {contenido}")

        await asyncio.gather(
            notificar(contenido),
            guardar_log(contenido)
        )

async def main():
    connection = await aio_pika.connect_robust(RABBIT_URL)
    channel = await connection.channel()

    queue = await channel.declare_queue("citas")

    await queue.consume(procesar_mensaje)

    print("Worker escuchando...")
    await asyncio.Future()  # correr infinito

asyncio.run(main())