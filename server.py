import socket
import time
from libreria import AlphaBot

PORT = 5000

bot = AlphaBot()

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(("0.0.0.0", PORT))
server.listen(1)
print("In attesa del client...")

conn, addr = server.accept()
print("Connesso:", addr)

while True:
    comando = conn.recv(1024).decode()
    print("Ricevuto:", comando)

    if comando == "w":
        bot.forward()
    elif comando == "s":
        bot.backward()
    elif comando == "d":
        bot.right()
    elif comando == "a":
        bot.left()
    elif comando == "q":
        conn.sendall("ciao".encode())
        break

    time.sleep(1)
    bot.stop()
    conn.sendall("fatto".encode())

bot.stop()
conn.close()
server.close()
