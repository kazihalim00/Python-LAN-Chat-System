import socket
import threading
import time
from datetime import datetime

# Connection Data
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
        try:
            client.send(message)
        except:
            pass

def get_time_diff(last_time):
    now = datetime.now()
    diff = now - last_time
    minutes = int(diff.total_seconds() / 60)
    if minutes < 1: return "Just now"
    elif minutes < 60: return f"{minutes}m ago"
    else: return "Long ago"

def send_user_list():
    user_status_list = []
    current_users = list(last_activity.keys())
    for nick in current_users:
        last_seen = last_activity[nick]
        status = get_time_diff(last_seen)
        is_online = nick in nicknames
        user_status_list.append(f"{nick}|{status}|{str(is_online)}")
    
    data = "USERS:" + ",".join(user_status_list)
    broadcast(data.encode('ascii'))

def activity_monitor():
    while True:
        time.sleep(30)
        now = datetime.now()
        to_remove = []
        for nick, last_seen in last_activity.items():
            diff = (now - last_seen).total_seconds() / 60
            if diff > 10 and nick not in nicknames:
                to_remove.append(nick)
        if to_remove:
            for nick in to_remove:
                del last_activity[nick]
            send_user_list()

def handle(client):
    while True:
        try:
            message = client.recv(1024)
            if message:
                if client in clients:
                    index = clients.index(client)
                    sender_nick = nicknames[index]
                    last_activity[sender_nick] = datetime.now()
                
                broadcast(message)
                time.sleep(0.1)  # Sticky Packet Fix
                send_user_list()
            else:
                remove_client(client)
                break
        except:
            remove_client(client)
            break

def remove_client(client):
    if client in clients:
        index = clients.index(client)
        clients.remove(client)
        client.close()
        nickname = nicknames[index]
        broadcast(f'{nickname} left the mission.'.encode('ascii'))
        time.sleep(0.1)
        nicknames.remove(nickname)
        send_user_list()

def receive():
    print(f"Mission Control Server running on port {PORT}...", flush=True)
    
    # Start Activity Monitor Thread
    threading.Thread(target=activity_monitor, daemon=True).start()

    while True:
        client, address = server.accept()
        print(f"Connected with {str(address)}", flush=True)
        
        client.send('NICK'.encode('ascii'))
        nickname = client.recv(1024).decode('ascii')
        nicknames.append(nickname)
        clients.append(client)
        last_activity[nickname] = datetime.now()
        
        print(f"Nickname is {nickname}", flush=True)
        broadcast(f"{nickname} joined the mission.".encode('ascii'))
        client.send('Connected to Mission Control.'.encode('ascii'))
        
        time.sleep(0.1)
        send_user_list()

        # Start Client Thread
        thread = threading.Thread(target=handle, args=(client,))
        thread.start()

if __name__ == "__main__":
    receive()