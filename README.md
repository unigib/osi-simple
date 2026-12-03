<div align="center">
  <img src="logo.png" alt="University of Gibraltar logo" width="200">

  # OSI Model: TCP in Action

  **University of Gibraltar | Networking classroom exercise**

  Explore how a message travels between a student computer and a cloud server.
</div>

---

The lecturer runs the listener on a cloud server; students run the sender on
their school computers and compare its output with the listener's output.
Together, you will connect the conversation to the layers of the OSI model.

## What you need

- Python 3 on both the server and each student computer. No extra Python
  packages are required.
- A terminal and a text editor. Git is optional.
- A repository URL, provided by the lecturer, and permission to download and
  run the files on the school computer.
- The server's public IPv4 address or IPv4-resolving hostname and port, provided
  by the lecturer. The default port is **9000**.

On Windows, open PowerShell and check Python with:

```powershell
py --version
```

If that does not work, try `python --version`. Use the command that works in
the examples below. If Python is not installed, ask school IT for an approved
installation. Python is available from [python.org/downloads](https://www.python.org/downloads/);
school computers may require administrator approval. Reopen PowerShell after
installation and check the version again.

## Students: download the exercise

The lecturer must provide the repository's web URL or another approved copy of
the files. If the repository is private, you will also need access to it.

### With Git

In PowerShell, go to a folder where you may save work, then run:

```powershell
git clone <repository-url>
cd osi-simple
```

Replace `<repository-url>` with the URL from your lecturer. If the cloned folder
has a different name, use that name in the `cd` command. If `git` is not
available, use the ZIP method below or ask school IT.

### Without Git

1. Open the repository web page supplied by your lecturer.
2. On GitHub, select **Code**, then **Download ZIP**. If your school uses a
   different host, use its download ZIP option instead.
3. Extract the ZIP to a folder where you may save work. Do not run the files
   from inside the ZIP.
4. Open PowerShell in the extracted folder containing `osi_sender.py` and
   `osi_listener.py`. For example, in File Explorer, open that folder, type
   `powershell` in the address bar, and press Enter.

## Students: send a message

1. Open `osi_sender.py` in a text editor. Replace `YOUR_SERVER_PUBLIC_IP`
   inside the quotes with the address or hostname provided by your lecturer.
   Leave the quotes in place. If the lecturer specifies another port, change
   `SERVER_PORT` as well.
2. Save the file and, in PowerShell in the same folder, run:

   ```powershell
   py osi_sender.py
   ```

   If you used `python --version` above, run `python osi_sender.py` instead.
3. Enter a name or classroom alias and a short message when prompted. Avoid
   sensitive information: the message is sent without encryption.
4. Observe the formatted application data, UTF-8 bytes, connection messages and
   server reply. Compare them with what the lecturer sees on the listener.

Run the sender again to send another message. It opens a new connection each
time.

## Lecturer: run the cloud listener

1. Install Python 3 using your server's approved method and check
   `python3 --version`.
2. Copy or clone the exercise files onto the server using your approved method.
   In a terminal, change to the directory containing `osi_listener.py`.
3. Allow inbound **TCP port 9000** in the cloud security group and any server
   firewall. Where possible, restrict access to the school's public IP addresses.
   Check school policy before exposing the service. If changing `PORT` in the
   listener, also update the firewall rules and tell students the new port.
4. Start the listener:

   ```sh
   python3 osi_listener.py
   ```

   `0.0.0.0:9000` means the listener is bound to all local IPv4 interfaces;
   it is not the address students should enter. Give them the server's public
   IPv4 address or an IPv4-resolving hostname and the port. Leave the listener
   running while students connect; press **Ctrl+C** to stop it.
5. Share the listener output with the class, subject to school privacy policy.
   It displays the client address, source port, received bytes and message.
   Cloud NAT or proxies may affect the address shown.

This is a teaching demo, not a secure public service: it has no authentication
or encryption and prints received data. Use it only for the exercise, restrict
access, and close the firewall rule when finished.

## Discussion

- **Layer 7, application:** The sender formats a simple `name|message` payload.
  The listener splits it and returns an `ACK|...` reply.
- **Layer 6, presentation:** The text is encoded as UTF-8 bytes and decoded
  again by the listener.
- **Layer 5, session:** The program describes the lifetime of the connection
  as a session; it does not implement a separate OSI session protocol.
- **Layer 4, transport:** TCP connects the programs using ports. Each sender
  connection normally uses a different client source port.
- **Layer 3, network:** IP addresses identify the endpoints. This demo uses
  IPv4 sockets.
- **Layers 2 and 1, data link and physical:** The operating system and network
  equipment handle these layers; the programs do not display Ethernet frames
  or physical signals.

The printed layer labels are a simplified teaching analogy, not a packet
capture. TCP is a byte stream, not a message protocol: the listener performs
one `recv(1024)`, so long or fragmented messages may be incomplete. Keep
messages short; the demo does not guarantee that even a short message arrives
in a single receive.

Questions to discuss:

1. Which parts of the output are text, and which are bytes? How does a
   non-ASCII character affect the byte count?
2. Which address and port identify the server? Which port identifies the
   student's end of the connection?
3. What changes if the listener is stopped or the port is blocked?
4. Why is it unsafe to send a password using this demo?

## Troubleshooting

- **Python or Git is not recognized:** Check the commands above or ask school
  IT. Git is not needed for the ZIP method.
- **Connection timed out:** Check the address, port, cloud and server firewall
  rules, and whether the school network allows outbound TCP on that port.
- **Connection refused:** Check that the listener is running and that the
  sender uses the correct address and port.
- **Other error:** Read the displayed error, check the address and network
  access, and ask the lecturer or school IT for help.
