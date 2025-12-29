import socket
import threading
import tkinter as tk
from tkinter import simpledialog, messagebox

class ChatClient:
    def __init__(self):
        self.HOST = '127.0.0.1'
        self.PORT = 6000
        
        msg = tk.Tk()
        msg.withdraw()
        self.nickname = simpledialog.askstring("Login", "Enter Nickname:", parent=msg)
        
        if not self.nickname:
            exit(0)
        self.connect_to_server()
    
    def connect_to_server(self):
        try:
            self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client.connect((self.HOST, self.PORT))
        except:
            messagebox.showerror("Network Error", f"Target unreachable")
            exit(0)
        self.gui_loop()

    def gui_loop(self):
        self.win = tk.Tk()
        self.win.title(f"Chat: {self.nickname}")
        self.win.geometry("980x650")

        self.input_area = tk.Entry(self.win)
        self.input_area.pack()
        
        send_btn = tk.Button(self.win, text="SEND")
        send_btn.pack()

        self.win.mainloop()

if __name__ == "__main__":
    client = ChatClient()