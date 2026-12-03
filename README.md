inter app that show <div align="center">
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
- The server hostname, **css41502.cs-unigib.org**, and the port provided by
  the lecturer. The default port is **9000**.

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

1. In PowerShell in the folder containing the files, run:

   ```powershell
   py osi_sender.py --port 9001
   ```

   The sender connects to `css41502.cs-unigib.org` by default. Replace `9001`
   with the port provided by your lecturer; the port defaults to 9000 if
   `--port` is omitted. If you used `python --version` above, run `python`
   instead of `py`. To connect to a different server, use
   `--host OTHER_HOSTNAME`.
2. Enter a name or classroom alias and a short message when prompted. Avoid
   sensitive information: the message is sent without encryption.
3. Observe the formatted application data, UTF-8 bytes, connection messages and
   server reply. Compare them with what the lecturer sees on the listener.

Run the sender again to send another message. It opens a new connection each
time.

## Students: visualize a Wireshark Ethernet frame

Python must include Tkinter (on Windows it is normally included). In PowerShell
in the exercise folder, run:

```powershell
py ethernet_viewer.py
```

In Wireshark, select a packet captured on an Ethernet interface. In the packet
details pane, expand the **Ethernet** section and any **802.1Q Virtual LAN**
sections, then right-click and choose **Copy > All Visible Items**. Paste the
copied text into the viewer and select **Show frame**. Scroll horizontally to
see all the fields; **Clear** starts again. The boxes are not drawn to scale.

The viewer reads the values Wireshark displays; it does not capture packets or
decode packet bytes. It shows Ethernet II type or IEEE 802.3 length, VLAN tags
when displayed, and any visible padding or frame check sequence (FCS).
Preamble and start-frame delimiter are normally not captured, and padding and
FCS may not be included in the capture or the copied details. A field marked
as not shown should not be assumed absent from the frame on the wire. Other
link types, such as Wi-Fi or Linux cooked capture, cannot be displayed as
Ethernet frames by this viewer. Avoid sharing captures containing sensitive
information.

## Lecturer: run the cloud listener

1. Install Python 3 using your server's approved method and check
   `python3 --version`.
2. Copy or clone the exercise files onto the server using your approved method.
   In a terminal, change to the directory containing `osi_listener.py`.
3. Choose an available TCP port, for example 9001, and start the listener:

   ```sh
   python3 osi_listener.py --port 9001
   ```

   If `--port` is omitted, the listener uses 9000. If the port is already in
   use, choose another or investigate with `sudo ss -ltnp 'sport = :9000'`
   (replace 9000 with the conflicting port). Stop another process only if you
   own it and it is safe to do so.
4. On AWS EC2, ensure the instance has a public IPv4 address (or an Elastic IP)
   and is in a subnet with a route to an internet gateway. In the instance's
   security group, add an inbound **Custom TCP** rule for the chosen port;
   restrict the source to the school's public IP address or range where possible.
   Also allow the port in the instance's OS firewall and check any custom network
   ACLs permit the traffic and return traffic. Check school policy before
   exposing the service.
5. `0.0.0.0` means the listener is bound to all local IPv4 interfaces; it is
   not the address students should enter. AWS maps the public IPv4 address to
   the instance's private address, so do not bind the listener to the public
   address. Ensure `css41502.cs-unigib.org` resolves to the instance's public
   IPv4 address and give students the chosen port. Leave the listener running
   while students connect; press **Ctrl+C** to stop it.
6. Share the listener output with the class, subject to school privacy policy.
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
- **Address already in use:** Another process is using the listener's port.
  Choose a free port with `--port`, update the firewall rules and tell students
  to use that same port.
- **Connection refused:** Check that the listener is running and that the
  sender uses the correct address and port.
- **Other error:** Read the displayed error, check the address and network
  access, and ask the lecturer or school IT for help.
