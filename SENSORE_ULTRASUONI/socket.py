import socket
import time
from libreria import AlphaBot

IP_PORT = ("0.0.0.0", 10000)
BUFFER_SIZE = 4096
SOGLIA = 20         # cm: se va avanti e l'ostacolo e piu vicino, si ferma
INTERVALLO = 0.2    # ogni quanti secondi manda la distanza al client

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
    connection.settimeout(0.05)  # recv non blocca: cosi si puo leggere il sensore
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

            # 2) sensore ultrasuoni
            dist = alphabot.distanza()
            if dist is not None:
                if movimento == "W" and dist < SOGLIA:
                    alphabot.stop()  # ostacolo davanti: si ferma da solo
                    movimento = None
                if time.time() - ultimo_invio > INTERVALLO:
                    connection.sendall(f"D:{dist:.0f}\n".encode())
                    ultimo_invio = time.time()
    finally:
        alphabot.cleanup()  # ferma sempre i motori, anche in caso di errore
        connection.close()
        s.close()

if __name__ == "__main__":
    main()
