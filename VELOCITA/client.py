import socket
from pynput import keyboard

IP_ROBOT = "192.168.1.100"   # cambia con l'IP del tuo AlphaBot
PORT = 5000

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((IP_ROBOT, PORT))
print("Connesso. Tieni premuto w a s d, u/p velocita, q per uscire.")

premuti = set()

def schiaccio(key):
    try:
        k = key.char
    except AttributeError:
        return
    if k in "wasd" and k not in premuti:
        premuti.add(k)
        client.sendall(k.encode())
    elif k in "up":                    # velocita: non va in premuti, cosi al rilascio non manda lo stop
        client.sendall(k.encode())

def rilascio(key):
    try:
        k = key.char
    except AttributeError:
        return
    if k in premuti:
        premuti.discard(k)
        client.sendall(b"x")               # stop al rilascio
    if k == "q":
        client.sendall(b"q")
        return False                       # chiude il listener

with keyboard.Listener(on_press=schiaccio, on_release=rilascio) as listener:
    listener.join()

client.close()
