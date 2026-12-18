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
    dati = conn.recv(1024).decode()
    if not dati:              # client disconnesso: ferma e esci
        break
    for c in dati:            # TCP può unire più comandi insieme
        if c == "w":
            bot.forward()
        elif c == "s":
            bot.backward()
        elif c == "d":
            bot.right()
        elif c == "a":
            bot.left()
        elif c == "u":        # aumenta velocita
            bot.increase_speed()
            print("Velocita:", bot.speed)
        elif c == "p":        # diminuisci velocita
            bot.decrease_speed()
            print("Velocita:", bot.speed)
        elif c == "x":        # tasto rilasciato
            bot.stop()
        elif c == "q":
            bot.stop()
            conn.close()
            server.close()
            exit()

bot.stop()
conn.close()
server.close()
