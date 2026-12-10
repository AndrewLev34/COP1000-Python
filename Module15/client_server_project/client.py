

import socket
import threading
import sys


host = '127.0.0.1'
port = 65432


def receieve_messages(sock):
    while True:
        try:
            msg = sock.recv(1024)
            if not msg:
                break
            print(msg.decode())
        except:
            print("An error occurred while receiving messages.")
            break


def start_client():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((host, port))
    print(f'Connected to {host}:{port}')
    thread = threading.Thread(target=receieve_messages, args=(sock,))
    thread.start()

    print("Connected to Server, Type 'quit' to exit")

    try:
        while True:
            msg = input()
            if msg == 'quit':
                break
            sock.sendall(msg.encode())
    except:
        print("An error occurred while sending messages.")
    finally:
        sock.close()

if __name__ == "__main__":
    start_client()
