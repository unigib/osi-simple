import argparse
import errno
import socket
import threading
from datetime import datetime

HOST = '0.0.0.0'  # Listen on all interfaces (Layer 3)
PORT = 9000       # Arbitrary non-privileged port (Layer 4)

def handle_client(conn, addr, port=PORT):
    client_ip, client_port = addr
    timestamp = datetime.now().strftime("%H:%M:%S")
    
    print(f"\n[{timestamp}] --- NEW CONNECTION ESTABLISHED ---")
    print(f"  [Layer 3 - Network]   Source IP:   {client_ip}")
    print(f"  [Layer 4 - Transport] Source Port: {client_port} -> Dest Port: {port} (TCP)")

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

def start_server(port=PORT):
    # AF_INET = IPv4 (Layer 3), SOCK_STREAM = TCP (Layer 4)
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            server.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        else:
            server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            server.bind((HOST, port))
        except OSError as e:
            if e.errno == errno.EADDRINUSE:
                raise SystemExit(
                    f"Error: TCP port {port} is already in use. "
                    "Stop the other listener or choose another port with --port."
                ) from e
            raise
        server.listen()
        print(f"=== OSI Demo Listener Active on {HOST}:{port} ===")
        print("Waiting for student connections...\n")

        while True:
            conn, addr = server.accept()
            thread = threading.Thread(target=handle_client, args=(conn, addr, port))
            thread.start()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the OSI demo TCP listener.")
    parser.add_argument("--port", type=int, default=PORT, help="TCP port to listen on (default: %(default)s)")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535")
    start_server(args.port)