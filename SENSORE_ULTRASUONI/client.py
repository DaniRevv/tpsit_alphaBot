import socket
import threading
from pynput import keyboard

IP_PORT = ("192.168.0.175", 10000)  # ip alphabot

COMANDI = {"w": "W", "s": "S", "a": "A", "d": "D"}

tasto_attivo = None  # per capire se in quell'istante e schiacciato un tasto

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)  # invia subito, senza attese
s.connect(IP_PORT)
print("Connessione effettuata!")
print("Tieni premuto W, S, A, D per muoverti. ESC per uscire.")


def ascolta_robot():
    # riceve lo stato dei sensori dal robot e lo mostra
    buffer = ""
    while True:
        try:
            datas = s.recv(1024)
        except OSError:
            break
        if not datas:
            break
        buffer += datas.decode()
        while "\n" in buffer:
            riga, buffer = buffer.split("\n", 1)
            if riga.startswith("O:") and len(riga) >= 4:
                sx, dx = riga[2] == "1", riga[3] == "1"
                print(f"Sinistro: {'OSTACOLO' if sx else 'libero  '} | "
                      f"Destro: {'OSTACOLO' if dx else 'libero  '}", end="\r")


def invia(msg):
    s.sendall((msg + "\n").encode())  # \n = fine comando


def premuto(tasto):
    global tasto_attivo
    c = getattr(tasto, "char", None)
    if c is not None:
        c = c.lower()  # funziona anche con Caps Lock / Shift
    if c in COMANDI and tasto_attivo != c:
        tasto_attivo = c
        invia(COMANDI[c])


def rilasciato(tasto):
    global tasto_attivo
    if tasto == keyboard.Key.esc:
        invia("EXIT")
        return False
    c = getattr(tasto, "char", None)
    if c is not None:
        c = c.lower()
    if c is not None and c == tasto_attivo:
        tasto_attivo = None
        invia("STOP")


def main():
    threading.Thread(target=ascolta_robot, daemon=True).start()
    with keyboard.Listener(on_press=premuto, on_release=rilasciato) as listener:
        listener.join()
    s.close()


if __name__ == "__main__":
    main()
