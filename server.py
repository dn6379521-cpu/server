import asyncio
import json
import os
import random
import websockets

PORT = int(os.environ.get("PORT", 8765))

# Estado global de los jugadores conectados
players = {}
connected_clients = {}

async def broadcast_state():
    if not connected_clients:
        return
    state = json.dumps({"type": "state", "players": players})
    await asyncio.gather(
        *[client.send(state) for client in connected_clients.keys()],
        return_exceptions=True
    )

async def handler(websocket):
    player_id = str(id(websocket))
    connected_clients[websocket] = player_id
    
    try:
        async for message in websocket:
            data = json.loads(message)
            
            if data["type"] == "join":
                # Crear jugador en una posición aleatoria del mundo plano
                players[player_id] = {
                    "name": data["name"][:15],
                    "x": random.randint(100, 700),
                    "y": random.randint(100, 500),
                    "color": [
                        random.randint(80, 255),
                        random.randint(80, 255),
                        random.randint(80, 255)
                    ]
                }
                await websocket.send(json.dumps({"type": "id", "id": player_id}))
                await broadcast_state()
                
            elif data["type"] == "move" and player_id in players:
                players[player_id]["x"] = data["x"]
                players[player_id]["y"] = data["y"]
                await broadcast_state()
                
    except websockets.exceptions.ConnectionClosed:
        pass
    finally:
        connected_clients.pop(websocket, None)
        players.pop(player_id, None)
        await broadcast_state()

async def main():
    print(f"Servidor iniciado en 0.0.0.0:{PORT}")
    async with websockets.serve(handler, "0.0.0.0", PORT):
        await asyncio.Future()  # Mantener corriendo

if __name__ == "__main__":
    asyncio.run(main())