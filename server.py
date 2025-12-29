import socket
import threading

HOST = '0.0.0.0'
PORT = 6000 

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind((HOST, PORT))
server.listen()

clients = []
nicknames = []

def broadcast(message):
    for client in clients:
        try: client.send(message)
        except: pass

def handle(client):
    while True:
        try:
            message = client.recv(1024)
            if message: broadcast(message)
            else: break
        except: break

def receive():
    print(f"Server running on port {PORT}...")
    while True:
        client, address = server.accept()
        client.send('NICK'.encode('ascii'))
        nickname = client.recv(1024).decode('ascii')
        nicknames.append(nickname)
        clients.append(client)
        
        thread = threading.Thread(target=handle, args=(client,))
        thread.start()

if __name__ == "__main__":
    receive()