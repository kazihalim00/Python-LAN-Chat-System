import socket
import tkinter as tk
from tkinter import simpledialog

class ChatClient:
    def __init__(self):
        msg = tk.Tk()
        msg.withdraw()
        self.nickname = simpledialog.askstring("Login", "Enter Nickname:", parent=msg)
        if not self.nickname: exit(0)
        self.gui_loop()

    def gui_loop(self):
        self.win = tk.Tk()
        self.win.title(f"Chat: {self.nickname}")
        self.win.geometry("400x400")
        
        self.input_area = tk.Entry(self.win)
        self.input_area.pack()
        
        tk.Button(self.win, text="SEND").pack()
        self.win.mainloop()

if __name__ == "__main__":
    client = ChatClient()