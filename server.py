
import socket
import threading

host = '127.0.0.1'
port = 65432
clients = {}  # client_id (int) -> conn
clients_lock = threading.Lock()
next_client_id = 1


def broadcast(message_bytes, sender_id=None):
    with clients_lock:
        for cid, client_conn in list(clients.items()):
            if cid != sender_id:
                try:
                    client_conn.sendall(message_bytes)
                except OSError:
                    clients.pop(cid, None)


def send_direct(target_id, message_bytes):
    with clients_lock:
        conn = clients.get(target_id)
    if conn is None:
        print(f"[Server]: Client {target_id} is not connected.")
        return False
    try:
        conn.sendall(message_bytes)
        return True
    except OSError:
        with clients_lock:
            clients.pop(target_id, None)
        print(f"[Server]: Failed to reach Client {target_id} (disconnected).")
        return False


def handle_client(conn, address):
    global next_client_id
    with clients_lock:
        cid = next_client_id
        next_client_id += 1
        clients[cid] = conn

    label = f"Client {cid}"
    print(f"\n{label} connected from {address}")
    try:
        conn.sendall(f"Connected as {label}".encode())
        broadcast(f"[{label} joined the chat]".encode(), sender_id=cid)

        while True:
            raw_msg = conn.recv(1024)
            if not raw_msg:
                break
            decoded_msg = raw_msg.decode()
            formatted = f"[{label}]: {decoded_msg}"
            print(f"\n{formatted}")
            broadcast(formatted.encode(), sender_id=cid)
    except OSError:
        pass
    finally:
        with clients_lock:
            clients.pop(cid, None)
        conn.close()
        print(f"\n{label} disconnected")
        broadcast(f"[{label} left the chat]".encode())


def server_send_loop():
    while True:
        try:
            msg = input().strip()
        except EOFError:
            break
        if not msg:
            continue
        if msg == 'quit':
            break
        if msg == '/list':
            with clients_lock:
                active = sorted(clients.keys())
            print(f"[Server]: Connected clients: {active or 'none'}")
            continue
        if msg.startswith('/to '):
            parts = msg.split(maxsplit=2)
            if len(parts) < 3 or not parts[1].isdigit():
                print("[Server]: Usage: /to <client_id> <message>")
                continue
            target_id = int(parts[1])
            body = parts[2]
            send_direct(target_id, f"[Server (DM)]: {body}".encode())
            continue

        broadcast(f"[Server]: {msg}".encode())


def start():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((host, port))
    server.listen()
    print(f"Server listening on {host}:{port}")
    print("Type a message to broadcast, '/to 1 hi' for DM, '/list', or 'quit'")

    send_thread = threading.Thread(target=server_send_loop, daemon=True)
    send_thread.start()

    while True:
        conn, address = server.accept()
        thread = threading.Thread(
            target=handle_client, args=(conn, address), daemon=True
        )
        thread.start()


if __name__ == "__main__":
    start()
