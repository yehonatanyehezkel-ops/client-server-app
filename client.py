import socket
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox

class ChatClientGUI:
    def __init__(self, host='192.168.1.222', port=10000):
        self.host = host
        self.port = port
        # יצירת Socket מבוסס IPv4 (AF_INET) ופרוטוקול TCP (SOCK_STREAM)
        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        
        # --- הגדרת הממשק הגרפי (GUI) ---
        self.root = tk.Tk()
        self.root.title("Chat Group 05 - GUI Client")
        self.root.geometry("500x500")

        self.chat_area = scrolledtext.ScrolledText(self.root, state='disabled', wrap=tk.WORD)
        self.chat_area.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        self.chat_area.tag_config("system", foreground="blue", font=("Arial", 10, "italic"))

        self.input_frame = tk.Frame(self.root)
        self.input_frame.pack(padx=10, pady=10, fill=tk.X)
        
        self.msg_entry = tk.Entry(self.input_frame)
        self.msg_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.msg_entry.bind("<Return>", lambda event: self.send_message()) 

        self.send_button = tk.Button(self.input_frame, text="Send", command=self.send_message)
        self.send_button.pack(side=tk.RIGHT)

        self.display_message("System: Welcome! Connecting to server...", "system")

        try:
            # ביצוע תהליך ה-Three-Way Handshake מול השרת בפורט 10000
            self.client_socket.connect((self.host, self.port))
            self.display_message(f"System: Connected to {self.host}:{self.port}", "system")
            self.display_message("System: Please enter your name to register.", "system")
            
            # הפרדת ה-Listening ל-Thread נפרד כדי למנוע את קפיאת ה-GUI (Main Loop)
            threading.Thread(target=self.receive_messages, daemon=True).start()
        except Exception as e:
            messagebox.showerror("Error", f"Could not connect to server: {e}")
            self.root.destroy()

        self.root.mainloop()

    def send_message(self):
        """שולח את הטקסט מתיבת הקלט לשרת כשכבת האפליקציה"""
        message = self.msg_entry.get()
        if message:
            try:
                # Encapsulation: המרת המחרוזת ל-Bytes (utf-8) לפני השליחה לרשת
                self.client_socket.send(message.encode('utf-8'))
                self.msg_entry.delete(0, tk.END) 
                
                if ":" in message:
                    self.display_message(f"You: {message}")
            except Exception as e:
                self.display_message(f"Error: {e}", "system")

    def receive_messages(self):
        """לולאה אינסופית המאזינה לנתונים נכנסים מה-Socket"""
        while True:
            try:
                # חסימה (Blocking) עד לקבלת מנה מהשרת; גודל ה-Buffer הוא 1024 בתים
                data = self.client_socket.recv(1024).decode('utf-8')
                if not data:
                    # קבלת מנה ריקה מעידה על סגירת חיבור (FIN) מהצד השני
                    break
                self.display_message(data)
            except:
                break
        self.display_message("System: Connection lost.", "system")

    def display_message(self, message, tag=None):
        self.chat_area.config(state='normal')
        if tag:
            self.chat_area.insert(tk.END, message + '\n', tag)
        else:
            self.chat_area.insert(tk.END, message + '\n')
        self.chat_area.config(state='disabled')
        self.chat_area.yview(tk.END)

if __name__ == "__main__":
    ChatClientGUI('192.168.1.222', 10000)