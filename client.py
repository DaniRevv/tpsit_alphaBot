import socket

IP_ROBOT = "192.168.1.100"   # cambia con l'IP del tuo AlphaBot
PORT = 5000

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((IP_ROBOT, PORT))

while True:
    comando = input("w a s d (q per uscire): ")
    client.sendall(comando.encode())
    print(client.recv(1024).decode())
    if comando == "q":
        break

client.close()
