import socket

# Replace with your Linux VM's public IP or domain name
SERVER_IP = "YOUR_SERVER_PUBLIC_IP"
SERVER_PORT = 9000

def send_message():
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
    print(f"[Layer 4/3] Opening TCP Socket to {SERVER_IP}:{SERVER_PORT}...")
    
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(5.0)
            s.connect((SERVER_IP, SERVER_PORT))  # Triggers TCP 3-way handshake
            
            print("[Layer 5] Session active. Transmitting payload...")
            s.sendall(encoded_bytes)
            
            # Wait for server response
            response = s.recv(1024).decode('utf-8')
            print(f"[Server Reply] {response}")
            
    except socket.timeout:
        print("\n[Error] Connection timed out. Check firewall/Security Group rules (Layer 3/4 block).")
    except ConnectionRefusedError:
        print("\n[Error] Connection refused. Is the listener running on port 9000? (Layer 4/7 issue).")
    except Exception as e:
        print(f"\n[Error] {e}")

if __name__ == "__main__":
    send_message()