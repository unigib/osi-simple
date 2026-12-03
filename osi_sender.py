import argparse
import socket

# Replace with your Linux VM's public IP or domain name
SERVER_IP = "YOUR_SERVER_PUBLIC_IP"
SERVER_PORT = 9000

def send_message(server_ip=SERVER_IP, server_port=SERVER_PORT):
    print("=== OSI Model Packet Sender ===")
    name = input("Enter your name: ").strip()
    msg = input("Enter your message: ").strip()

    # Layer 7: Application Protocol Formatting
    app_payload = f"{name}|{msg}"
    print(f"\n[Layer 7] Formatted Application Data: '{app_payload}'")

    # Layer 6: Presentation (Encoding to bytes)
    encoded_bytes = app_payload.encode('utf-8')
    print(f"[Layer 6] Encoded to UTF-8 Bytes:     {encoded_bytes}")

    # Layers 5, 4, 3: Session, Transport (TCP), Network (IP)
    print(f"[Layer 4/3] Opening TCP Socket to {server_ip}:{server_port}...")
    
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(5.0)
            s.connect((server_ip, server_port))  # Triggers TCP 3-way handshake
            
            print("[Layer 5] Session active. Transmitting payload...")
            s.sendall(encoded_bytes)
            
            # Wait for server response
            response = s.recv(1024).decode('utf-8')
            print(f"[Server Reply] {response}")
            
    except socket.timeout:
        print("\n[Error] Connection timed out. Check firewall/Security Group rules (Layer 3/4 block).")
    except ConnectionRefusedError:
        print(f"\n[Error] Connection refused. Is the listener running on port {server_port}? (Layer 4/7 issue).")
    except Exception as e:
        print(f"\n[Error] {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Send a message to the OSI demo listener.")
    parser.add_argument("--host", default=SERVER_IP, help="listener's public IPv4 address or hostname")
    parser.add_argument("--port", type=int, default=SERVER_PORT, help="listener's TCP port (default: %(default)s)")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535")
    send_message(args.host, args.port)