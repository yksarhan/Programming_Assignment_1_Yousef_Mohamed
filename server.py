import socket
import threading
import os
from datetime import datetime

# --- Configuration constants ---
PORT = 5050
SERVER = socket.gethostbyname(socket.gethostname())
ADDR = (SERVER, PORT)

FORMAT = 'utf-8'
DISCONNECT_MESSAGE = 'exit'
LIST_COMMAND = 'list'

# Directory where server keeps files to serve
REPO_DIR = 'server_files'

# In-memory cache of clients
client_cache = []  # list of dicts: { name, addr, connected_at, disconnected_at }

# Maximum number of concurrent clients
MAX_CLIENTS = 3

# Create server socket
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(ADDR)


def handle_client(conn, addr, client_name):
    """
    Handle the life cycle of a client connection:
    - Receive commands / messages
    - Respond with ACK
    - List repository, send file
    - Cleanly disconnect on "exit"
    """
    

    connect_time = datetime.now()
    
    client_cache.append({
        'name': client_name,
        'address': addr,
        'connected_at': connect_time,
        'disconnected_at': None
    })
    
    print(f"{client_name} connected from {addr} at {connect_time}")
    
    try:
        # Optionally, send a welcome message
        conn.send(f"Welcome, {client_name}!".encode(FORMAT))

        while True:
            # Receive request from client
            data = conn.recv(4096)
            if not data:
                # Connection closed by client
                break

            # Decode the received byte data into a string
            # using the specified encoding format,
            # and remove any leading or trailing whitespace characters.
            message = data.decode(FORMAT).strip() 
            print(f"[{client_name}] received: {message}") 
            # Log the cleaned message along with the client's name for debugging or monitoring purposes

            if message.lower() == DISCONNECT_MESSAGE:
                # Client wants to exit
                conn.send(" Goodbye!".encode(FORMAT))
                break

            elif message.lower() == LIST_COMMAND:
                # Client requests list of files
                try:
                    files = os.listdir(REPO_DIR)
                    if not files:
                        response = "No files available"
                    else:
                        response = "Files: " + ", ".join(files)
                except FileNotFoundError:
                    response = "Repository directory not found"
                conn.send(response.encode(FORMAT))

            else:
                # Interpret message as file request or normal chat
                filepath = os.path.join(REPO_DIR, message)
                if os.path.isfile(filepath):
                    # Found the file — stream it
                    conn.send(f"STARTFILE:{message}".encode(FORMAT))
                    # Open in binary mode and send in chunks
                    with open(filepath, 'rb') as f:
                        while True:
                            chunk = f.read(4096)
                            if not chunk:
                                break
                            conn.send(chunk)
                    # After done, send a delimiter or signal
                    conn.send(b" ENDFILE\n")
                else:
                    # Not a file, treat as regular message
                    # Echo with "ACK"
                    resp = f"ACK: {message}"
                    conn.send(resp.encode(FORMAT))

    except Exception as e:
        print(f"Error with {client_name}: {e}")

    finally:
        # Mark disconnection time
        for rec in client_cache:
            if rec['name'] == client_name and rec['disconnected_at'] is None:
                rec['disconnected_at'] = datetime.now()
                break
        conn.close()
        print(f"{client_name} disconnected.")


def start():
    """ Main server loop: accept clients, limit concurrency. """
    server.listen()
    print(f"Server listening on {SERVER}:{PORT}...")

    while True:
        # Enforce max client count
        active_clients = sum(1 for rec in client_cache if rec['disconnected_at'] is None)
        if active_clients >= MAX_CLIENTS:
            print("Max clients reached. Waiting for a free slot...")
            # Optionally sleep a bit before retrying
            continue

        conn, addr = server.accept()
        # Assign client name
        client_id = len(client_cache) + 1
        client_name = f"Client{client_id:02d}"

        thread = threading.Thread(target=handle_client, args=(conn, addr, client_name))
        thread.start()
        print(f"Spawned thread for {client_name}. Total threads: {threading.active_count() - 1}")


if __name__ == "__main__":
    # Ensure repository directory exists (you can also require manual creation)
    if not os.path.isdir(REPO_DIR):
        os.makedirs(REPO_DIR)
    start()
