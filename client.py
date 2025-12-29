import socket
import threading
import tkinter as tk
from tkinter import simpledialog, messagebox
import queue

class ChatClient:
    def __init__(self):
        self.HOST = '127.0.0.1'
        self.PORT = 6000
        
        self.THEME = {
            'bg_main': '#0f172a', 'bg_sidebar': '#1e293b',
            'text_main': '#f8fafc', 'accent': '#38bdf8',
            'status_online': '#22c55e', 'bg_input': '#1e293b'
        }
        
        msg = tk.Tk()
        msg.withdraw()
        self.nickname = simpledialog.askstring("Login", "Enter Nickname:", parent=msg)
        if self.nickname:
            self.connect_to_server()
            self.gui_loop()

    def connect_to_server(self):
        try:
            self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client.connect((self.HOST, self.PORT))
            threading.Thread(target=self.receive, daemon=True).start()
        except:
            messagebox.showerror("Error", "Connection Failed")
            exit(0)

    def gui_loop(self):
        self.win = tk.Tk()
        self.win.configure(bg=self.THEME['bg_main'])
        self.win.title(f"Mission Control: {self.nickname}")
        self.win.geometry("980x650")
        
        sidebar = tk.Frame(self.win, bg=self.THEME['bg_sidebar'], width=200)
        sidebar.pack(side='right', fill='y')
        
        self.input_area = tk.Entry(self.win, bg=self.THEME['bg_input'], fg='white')
        self.input_area.pack(side='bottom', fill='x', padx=10, pady=10)
        self.win.mainloop()
    
    def receive(self):
        while True:
            try:
                msg = self.client.recv(1024).decode('ascii')
                if msg == 'NICK': self.client.send(self.nickname.encode('ascii'))
            except: break

if __name__ == "__main__":
    client = ChatClient()