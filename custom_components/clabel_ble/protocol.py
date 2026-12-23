"""CT221B, same on-wire format as the working browser prototype."""

import asyncio
import unicodedata

UART = "49535343-fe7d-4ae5-8fa9-9fafd205e455"
RX = "49535343-8841-43f4-a8d4-ecbe34729bb3"


def encode(text: str) -> bytes:
    line = "".join(
        c
        for c in unicodedata.normalize("NFD", text.strip())
        if not unicodedata.combining(c)
    )
    if not (1 <= len(line) <= 48 and line.isascii() and line.isprintable()):
        raise ValueError("Utilisez une ligne de 1 à 48 caractères latins simples.")
    if '"' in line or "\\" in line:
        raise ValueError("Guillemets doubles et barres obliques inverses interdits.")
    return f'CLS\r\nTEXT 12,12,"2",0,1,1,"{line}"\r\nPRINT 1,1\r\n'.encode("ascii")


async def transmit(client, payload: bytes) -> None:
    service = client.services.get_service(UART)
    channel = service.get_characteristic(RX) if service else None
    if not channel or not {"write", "write-without-response"}.intersection(
        channel.properties
    ):
        raise RuntimeError("Canal UART RX absent ou inaccessible.")
    response = "write" in channel.properties
    for i in range(0, len(payload), 20):
        await client.write_gatt_char(channel, payload[i : i + 20], response=response)
        await asyncio.sleep(0.025 if len(payload) > 250 else 0.1)
