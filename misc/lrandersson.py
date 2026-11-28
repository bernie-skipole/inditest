# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "indipyclient>=0.9.5"
# ]
# ///

# Test as given in issue 9
# Showing client closes promptly when server closes the connection


import asyncio, time
import indipyclient

DEF = (b"<defSwitchVector device='Dev' name='CONNECTION' state='Idle' perm='rw' rule='OneOfMany'>"
       b"<defSwitch name='CONNECT'>Off</defSwitch><defSwitch name='DISCONNECT'>On</defSwitch>"
       b"</defSwitchVector>\n")

class Client(indipyclient.IPyClient):
    lost = None
    async def rxevent(self, event):
        if event.eventtype == "ConnectionLost" and self.lost is None:
            self.lost = time.monotonic()

async def main():
    closed = None
    async def handle(reader, writer):
        nonlocal closed
        writer.write(DEF)
        await writer.drain()
        await asyncio.sleep(0.5)
        writer.close()          # server closes the socket cleanly
        closed = time.monotonic()
    server = await asyncio.start_server(handle, "127.0.0.1", 0)
    client = Client(indihost="127.0.0.1", indiport=server.sockets[0].getsockname()[1])
    task = asyncio.create_task(client.asyncrun())
    await asyncio.sleep(2)
    print("2 s after start: connected =", client.connected, "| ConnectionLost received:", client.lost is not None)
    while client.lost is None:
        await asyncio.sleep(0.1)
    print(f"ConnectionLost {client.lost - closed:.1f} s after the server closed the socket")
    client.shutdown()
    await task
    server.close()

asyncio.run(main())
