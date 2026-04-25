import asyncio
import httpx

URL = "http://localhost:8000/crear_cita"

async def enviar(i):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            URL,
            params={
                "nombre_paciente": f"Paciente{i}",
                "horario": "10am"
            }
        )
        print(response.json())

async def main():
    tareas = [enviar(i) for i in range(20)]
    await asyncio.gather(*tareas)

asyncio.run(main())