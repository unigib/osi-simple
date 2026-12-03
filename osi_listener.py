import socket
import threading
from datetime import datetime

HOST = '0.0.0.0'  # Listen on all interfaces (Layer 3)
PORT = 9000       # Arbitrary non-privileged port (Layer 4)

def handle_client(conn, addr):
    client_ip, client_port = addr
    timestamp = datetime.now().strftime("%H:%M:%S")
    
    print(f"\n[{timestamp}] --- NEW CONNECTION ESTABLISHED ---")
    print(f"  [Layer 3 - Network]   Source IP:   {client_ip}")
    print(f"  [Layer 4 - Transport] Source Port: {client_port} -> Dest Port: {PORT} (TCP)")

    try:
        # Receive raw bytes (Layers 1 & 2 physical/frame delivery abstracted by OS)
        raw_data = conn.recv(1024)
        if not raw_data:
            return

        print(f"  [Layer 6 - Present.]  Raw Bytes:   {raw_data} ({len(raw_data)} bytes)")

        # Decode bytes to UTF-8 string
        decoded_str = raw_data.decode('utf-8')
        
        # Parse custom Layer 7 protocol: "SENDER|MESSAGE"
        if "|" in decoded_str:
            sender, message = decoded_str.split("|", 1)
            print(f"  [Layer 7 - Applicat.] Protocol:    CUSTOM-MSG/1.0")
            print(f"                        From:        {sender}")
            print(f"                        Payload:     '{message}'")
            
            # Send Layer 7 acknowledgment back
            ack = f"ACK|Server received {len(raw_data)} bytes from {sender}"
            conn.sendall(ack.encode('utf-8'))
        else:
            print(f"  [Layer 7 - Error]     Malformed application payload: {decoded_str}")
            conn.sendall(b"ERR|Invalid protocol format")

    except UnicodeDecodeError:
        print("  [Layer 6 - Error]     Failed UTF-8 decoding (Presentation mismatch)")
    except Exception as e:
        print(f"  [Error]               {e}")
    finally:
        conn.close()
        print(f"[{timestamp}] --- SESSION CLOSED (Layer 5 teardown) ---")

def start_server():
    # AF_INET = IPv4 (Layer 3), SOCK_STREAM = TCP (Layer 4)
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen()
        print(f"=== OSI Demo Listener Active on {HOST}:{PORT} ===")
        print("Waiting for student connections...\n")

        while True:
            conn, addr = server.accept()
            thread = threading.Thread(target=handle_client, args=(conn, addr))
            thread.start()

if __name__ == "__main__":
    start_server()