import socket
import threading

HOST = '0.0.0.0'
PORT = 6000 

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind((HOST, PORT))
server.listen()

def receive():
    print(f"Server running on port {PORT}...")
    while True:
        client, address = server.accept()
        print(f"Connected with {str(address)}")
        client.send('Connected to Server.'.encode('ascii'))
        client.close()

if __name__ == "__main__":
    receive()