import socket
import threading
import tkinter as tk
from tkinter import simpledialog, messagebox
import queue
from datetime import datetime

class ChatClient:
    def __init__(self):
        self.HOST = '127.0.0.1'
        self.PORT = 6000
        self.msg_queue = queue.Queue()
        self.user_colors = {} 

        # === THEME SETTINGS ===
        self.THEME = {
            'bg_main': '#0f172a', 'bg_sidebar': '#1e293b', 'bg_input': '#1e293b',
            'card_bg': '#1e293b', 'text_main': '#f8fafc', 'text_dim': '#94a3b8',
            'accent': '#38bdf8', 'system_text': '#64748b', 'btn_bg': '#0ea5e9',
            'status_online': '#22c55e', 'status_offline': '#64748b'
        }
        self.FONTS = {
            'header': ("Verdana", 12, "bold"), 'msg_name': ("Verdana", 10, "bold"),
            'msg_text': ("Verdana", 10), 'time': ("Verdana", 8),
            'input': ("Verdana", 11), 'system': ("Verdana", 9, "italic")
        }

        msg = tk.Tk()
        msg.withdraw()
        self.nickname = simpledialog.askstring("Login", "Enter Nickname:", parent=msg)
        if not self.nickname: exit(0)
        self.connect_to_server()
        self.gui_loop()

    def connect_to_server(self):
        try:
            self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client.connect((self.HOST, self.PORT))
            threading.Thread(target=self.receive, daemon=True).start()
        except:
            messagebox.showerror("Network Error", f"Target unreachable")
            exit(0)

    def get_color(self, name):
        if name not in self.user_colors:
            colors = ['#f472b6', '#a78bfa', '#34d399', '#fbbf24', '#60a5fa', '#ef4444']
            ascii_sum = sum(ord(c) for c in name)
            self.user_colors[name] = colors[ascii_sum % len(colors)]
        return self.user_colors[name]

    def gui_loop(self):
        self.win = tk.Tk()
        self.win.configure(bg=self.THEME['bg_main'])
        self.win.title(f"Mission Control: {self.nickname}")
        self.win.geometry("980x650")

        # Sidebar
        sidebar = tk.Frame(self.win, bg=self.THEME['bg_sidebar'], width=240)
        sidebar.pack(side='right', fill='y')
        sidebar.pack_propagate(False)
        tk.Label(sidebar, text="ACTIVE AGENTS", bg=self.THEME['bg_sidebar'], fg=self.THEME['text_dim'], font=("Verdana", 9, "bold"), pady=20).pack(anchor='w', padx=20)
        self.user_list_frame = tk.Frame(sidebar, bg=self.THEME['bg_sidebar'])
        self.user_list_frame.pack(fill='both', expand=True, padx=10)

        # Chat Area
        chat_area = tk.Frame(self.win, bg=self.THEME['bg_main'])
        chat_area.pack(side='left', fill='both', expand=True)
        header = tk.Frame(chat_area, bg=self.THEME['bg_main'], height=60)
        header.pack(fill='x', padx=20, pady=10)
        tk.Label(header, text="MISSION CONTROL", font=("Verdana", 14, "bold"), bg=self.THEME['bg_main'], fg=self.THEME['text_main']).pack(side='left')

        self.canvas = tk.Canvas(chat_area, bg=self.THEME['bg_main'], highlightthickness=0)
        self.scrollbar = tk.Scrollbar(chat_area, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg=self.THEME['bg_main'])
        self.scrollable_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw", width=680)
        chat_area.bind('<Configure>', lambda e: self.canvas.itemconfig(self.canvas.find_withtag("all")[0], width=e.width))
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side="top", fill="both", expand=True, padx=10)
        self.scrollbar.place(relx=1, rely=0, relheight=1, anchor='ne')

        # Input
        input_frame = tk.Frame(chat_area, bg=self.THEME['bg_input'], height=70)
        input_frame.pack(side='bottom', fill='x', padx=20, pady=20)
        input_frame.pack_propagate(False)
        self.input_area = tk.Entry(input_frame, bg=self.THEME['bg_input'], fg='white', font=self.FONTS['input'], insertbackground='white', relief='flat')
        self.input_area.pack(side='left', fill='both', expand=True, padx=15, pady=15)
        self.input_area.bind('<Return>', self.write)
        self.input_area.focus_set()
        
        send_btn = tk.Label(input_frame, text=" SEND ", bg=self.THEME['btn_bg'], fg='white', font=("Verdana", 9, "bold"), cursor="hand2")
        send_btn.pack(side='right', padx=15)
        send_btn.bind("<Button-1>", self.write)

        self.win.protocol("WM_DELETE_WINDOW", self.stop)
        self.win.after(100, self.process_queue)
        self.win.mainloop()

    def process_queue(self):
        try:
            while True:
                msg_data = self.msg_queue.get_nowait()
                msg_type, content = msg_data
                if msg_type == "ERROR":
                    messagebox.showerror("Error", "Connection lost!")
                    self.stop()
                elif msg_type == "USER_LIST":
                    self.update_user_list(content)
                else:
                    self.add_message_card(msg_type, content)
        except queue.Empty: pass
        self.win.after(100, self.process_queue)

    def update_user_list(self, raw_data):
        for widget in self.user_list_frame.winfo_children(): widget.destroy()
        users = raw_data.split(',')
        for user_data in users:
            try:
                if '|' in user_data:
                    parts = user_data.split('|')
                    name, status = parts[0], parts[1]
                    is_online = (parts[2] == "True")
                    card = tk.Frame(self.user_list_frame, bg=self.THEME['bg_sidebar'], pady=5)
                    card.pack(fill='x', pady=2)
                    dot_color = self.THEME['status_online'] if is_online else self.THEME['status_offline']
                    tk.Label(card, text="●", fg=dot_color, bg=self.THEME['bg_sidebar'], font=("Arial", 12)).pack(side='left', padx=(5,5))
                    info = tk.Frame(card, bg=self.THEME['bg_sidebar'])
                    info.pack(side='left', fill='x')
                    tk.Label(info, text=name, fg=self.THEME['text_main'] if is_online else self.THEME['text_dim'], bg=self.THEME['bg_sidebar'], font=("Verdana", 10)).pack(anchor='w')
                    tk.Label(info, text=status, fg=self.THEME['text_dim'], bg=self.THEME['bg_sidebar'], font=("Verdana", 8)).pack(anchor='w')
            except: pass

    def add_message_card(self, msg_type, message):
        row = tk.Frame(self.scrollable_frame, bg=self.THEME['bg_main'], pady=8)
        row.pack(fill='x', padx=20)
        time_str = datetime.now().strftime("%H:%M")
        if msg_type in ['me', 'other']:
            try:
                sender, clean_msg = message.split(": ", 1)
                card = tk.Frame(row, bg=self.THEME['card_bg'])
                card.pack(fill='x')
                tk.Frame(card, bg=self.get_color(sender), width=4).pack(side='left', fill='y')
                content = tk.Frame(card, bg=self.THEME['card_bg'], padx=15, pady=10)
                content.pack(side='left', fill='both', expand=True)
                header = tk.Frame(content, bg=self.THEME['card_bg'])
                header.pack(fill='x')
                tk.Label(header, text=sender, fg=self.get_color(sender), bg=self.THEME['card_bg'], font=self.FONTS['msg_name']).pack(side='left')
                tk.Label(header, text=time_str, fg=self.THEME['text_dim'], bg=self.THEME['card_bg'], font=self.FONTS['time']).pack(side='right')
                tk.Label(content, text=clean_msg, fg=self.THEME['text_main'], bg=self.THEME['card_bg'], font=self.FONTS['msg_text'], justify='left', wraplength=550).pack(anchor='w', pady=(5,0))
            except: return
        elif msg_type == 'info':
            sys = tk.Frame(row, bg=self.THEME['bg_main'])
            sys.pack(fill='x', pady=5)
            tk.Label(sys, text=f"——— {message} ———", fg=self.THEME['system_text'], bg=self.THEME['bg_main'], font=self.FONTS['system']).pack(anchor='center')
        self.canvas.update_idletasks()
        self.canvas.yview_moveto(1.0)

    def write(self, event=None):
        msg = self.input_area.get().strip()
        if msg == "": return 
        try:
            self.client.send(f"{self.nickname}: {msg}".encode('ascii'))
            self.input_area.delete(0, 'end')
        except: messagebox.showerror("Error", "Failed")

    def receive(self):
        while True:
            try:
                msg = self.client.recv(1024).decode('ascii')
                if msg == 'NICK': self.client.send(self.nickname.encode('ascii'))
                elif msg.startswith('USERS:'): self.msg_queue.put(('USER_LIST', msg.split("USERS:")[1]))
                elif msg:
                    if msg.startswith(f"{self.nickname}:"): self.msg_queue.put(('me', msg))
                    elif any(x in msg for x in ["joined", "left", "Connected"]): self.msg_queue.put(('info', msg))
                    else: self.msg_queue.put(('other', msg))
                else:
                    self.client.close(); self.msg_queue.put(("ERROR", "")); break
            except:
                self.client.close(); self.msg_queue.put(("ERROR", "")); break
    
    def stop(self):
        self.win.destroy(); self.client.close(); exit(0)

if __name__ == "__main__":
    client = ChatClient()