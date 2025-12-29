import socket
import threading
import time
from datetime import datetime

HOST = '0.0.0.0'
PORT = 6000 

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind((HOST, PORT))
server.listen()

clients = []
nicknames = []
last_activity = {}

def broadcast(message):
    for client in clients:
        try: client.send(message)
        except: pass

def activity_monitor():
    while True:
        time.sleep(30)
        now = datetime.now()
        to_remove = []
        for nick, last_seen in last_activity.items():
            diff = (now - last_seen).total_seconds() / 60
            if diff > 10 and nick not in nicknames:
                to_remove.append(nick)
        for nick in to_remove:
            del last_activity[nick]

def handle(client):
    while True:
        try:
            message = client.recv(1024)
            if message: broadcast(message)
            else: break
        except: break

def receive():
    print(f"Server running...")
    threading.Thread(target=activity_monitor, daemon=True).start()
    while True:
        client, addr = server.accept()
        client.send('NICK'.encode('ascii'))
        nick = client.recv(1024).decode('ascii')
        nicknames.append(nick)
        clients.append(client)
        last_activity[nick] = datetime.now()
        threading.Thread(target=handle, args=(client,)).start()

if __name__ == "__main__":
    receive()