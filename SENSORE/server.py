import socket
import time
from libreria import AlphaBot

IP_PORT = ("0.0.0.0", 10000)
BUFFER_SIZE = 4096
INTERVALLO = 0.2    # ogni quanti secondi manda lo stato dei sensori al client


def command_alphabot(a, c):
    if c == "W":
        a.forward()
    elif c == "S":
        a.backward()
    elif c == "D":
        a.right()
    elif c == "A":
        a.left()
    elif c == "STOP":
        a.stop()


def main():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # riavvio senza "Address already in use"
    s.bind(IP_PORT)
    s.listen()
    print("Server in attesa di connessione...")
    connection, address = s.accept()
    connection.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    connection.settimeout(0.05)  # recv non blocca: cosi si possono leggere i sensori
    print(f"Client connesso: {address}")

    alphabot = AlphaBot()
    buffer = ""
    running = True
    movimento = None    # ultimo comando di movimento attivo
    ultimo_invio = 0

    try:
        while running:
            # 1) comandi dal client
            try:
                datas = connection.recv(BUFFER_SIZE)
                if not datas:  # il client ha chiuso la connessione
                    break
                buffer += datas.decode()
            except socket.timeout:
                pass  # nessun comando in arrivo: va bene

            # estrae tutti i comandi completi (terminati da \n)
            while "\n" in buffer:
                command, buffer = buffer.split("\n", 1)
                command = command.strip().upper()
                print(f"Ricevuto {command}")
                if command == "EXIT":
                    running = False
                    break
                if command == "STOP":
                    movimento = None
                else:
                    movimento = command
                command_alphabot(alphabot, command)

            # 2) sensori infrarossi (letti a ogni giro, anche senza comandi)
            sx = alphabot.ostacolo_sx()
            dx = alphabot.ostacolo_dx()
            if movimento == "W" and (sx or dx):
                alphabot.stop()   # ostacolo davanti: si ferma da solo
                movimento = None
            if time.time() - ultimo_invio > INTERVALLO:
                connection.sendall(f"O:{int(sx)}{int(dx)}\n".encode())
                ultimo_invio = time.time()
    except (ConnectionError, socket.timeout):
        print("Connessione persa")
    finally:
        alphabot.cleanup()  # ferma sempre i motori, anche in caso di errore
        connection.close()
        s.close()


if __name__ == "__main__":
    main()