import socket
import threading

HOST = "192.168.1.222" 
PORT = 10000

# מילון לשמירת לקוחות מחוברים
clients = {}

def handle_client(conn, addr):
    """פונקציה לניהול תקשורת עם לקוח ספציפי ב-Thread נפרד"""
    print(f"Client connected from: {addr}")
    username = None
    try:
        # קבלת ההודעה הראשונה מהלקוח (שם המשתמש)
        data = conn.recv(1024)
        if not data:
            return
        
        username = data.decode('utf-8').strip()
        clients[username] = conn
        print(f"User '{username}' is now online. Total: {len(clients)}")
        
        # --- עדכון: שליחת הודעת ברכה והוראות מפורטות מיד עם ההתחברות ---
        welcome_msg = (
            f"Welcome {username}!\n"
            f"Instructions:\n"
            f"1. To send a message use: 'target:message'\n"
            f"2. To disconnect type: 'exit'\n"
            "------------------------------------------\n"
        )
        conn.sendall(welcome_msg.encode('utf-8'))
        # -------------------------------------------------------------

        # לולאה לקבלת הודעות וניתובן בזמן אמת
        while True:
            data = conn.recv(1024)
            if not data: 
                break
            
            message_str = data.decode("utf-8").strip()
            
            # בדיקה אם המשתמש רוצה להתנתק
            if message_str.lower() == 'exit':
                print(f"User '{username}' requested to disconnect.")
                break 
            
            if ":" in message_str:
                target_name, content = message_str.split(":", 1)
                
                if target_name in clients:
                    target_conn = clients[target_name]
                    forward_msg = f"FROM {username}: {content}\n"
                    target_conn.sendall(forward_msg.encode('utf-8'))
                    conn.sendall(f"Message sent to {target_name}.\n".encode('utf-8'))
                else:
                    conn.sendall(f"Error: User '{target_name}' not found.\n".encode('utf-8'))
            else:
                # הודעת שגיאה במקרה שהמשתמש בכל זאת שכח את הפורמט
                conn.sendall("Format error. Use 'target:message' or 'exit' to quit\n".encode('utf-8'))

    except (ConnectionResetError, ConnectionAbortedError, Exception) as e:
        print(f"Error with {addr}: {e}")
    finally:
        # ניקוי המשאבים וסגירת החיבור (כאן נוצר ה-FIN ב-Wireshark)
        if username and username in clients:
            del clients[username]
            print(f"User '{username}' disconnected.")
        conn.close()

def start_server():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        server_socket.bind((HOST, PORT))
    except Exception as e:
        print(f"Bind failed: {e}")
        return

    server_socket.listen(5)
    print(f"Server listening on {HOST}:{PORT}")

    while True:
        conn, addr = server_socket.accept()
        client_thread = threading.Thread(target=handle_client, args=(conn, addr))
        client_thread.daemon = True
        client_thread.start()

if __name__ == "__main__":
    start_server()
