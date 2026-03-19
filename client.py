import socket
#this is CPSC 441, Assignment 1, for the client side of the file transfer and chat application.
# --- Configuration constants ---
PORT = 5050
SERVER = socket.gethostbyname(socket.gethostname())  # Get local machine’s IP
ADDR = (SERVER, PORT)

FORMAT = 'utf‑8'
DISCONNECT_MESSAGE = 'exit'
LIST_COMMAND = 'list'

# Create a TCP/IP socket for the client
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect(ADDR)  # Connect to the server at address ADDR

def send_message(message):
    """Sends a message to the server and prints the response."""
    client.send(message.encode(FORMAT))
    response = client.recv(2048).decode(FORMAT)
    print(f"Server: {response}")

def start_client():
    """Starts the client interaction loop."""
    print(f"Connected to server at {SERVER}:{PORT}")
    while True:
        message = input("You: ")
        if message.lower() == DISCONNECT_MESSAGE:
            # If user enters the disconnect command, send it and exit loop
            send_message(DISCONNECT_MESSAGE)
            break
        elif message.lower() == LIST_COMMAND:
            # If user wants a list of files, send the list‐command
            send_message(LIST_COMMAND)
        else:
            # Otherwise send whatever message (file request or chat)
            send_message(message)

    # After exiting loop, close the socket and report
    client.close()
    print("Disconnected from server.")

def send_and_receive(message):
    """
    Sends a message to the server and handles the response.
    Distinguishes between normal text responses and file transfers.
    """
    client.send(message.encode(FORMAT))
    header = client.recv(4096).decode(FORMAT)
    if header.startswith("STARTFILE:"):
        # The server is initiating a file transfer
        filename = header.split(":", 1)[1]
        print(f"Receiving file: {filename}")
        with open("downloaded_" + filename, "wb") as f:
            while True:
                chunk = client.recv(4096)
                # Check for end‐of‐file marker
                if chunk.endswith(b"ENDFILE"):
                    # Write everything before the marker, then break
                    f.write(chunk[:-len(b"ENDFILE")])
                    break
                else:
                    # Write all the received bytes
                    f.write(chunk)
        print(f"File {filename} received and saved as downloaded_{filename}")
    else:
        # It's a standard text response from the server
        print(f"Server: {header}")

if __name__ == "__main__":
    # Entry point for the client application
    start_client()
