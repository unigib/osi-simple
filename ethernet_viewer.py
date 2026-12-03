"""Visualize Ethernet fields copied from Wireshark's packet details."""

import re
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk


ETHERNET_HEADER = re.compile(r"^(?:Ethernet II|IEEE 802\.3 Ethernet|Ethernet 802\.3)\b", re.I)
VLAN_HEADER = re.compile(r"^(?:IEEE )?802\.1(?:Q|ad)\b", re.I)
MAC_ADDRESS = re.compile(r"\b(?:[0-9a-f]{2}:){5}[0-9a-f]{2}\b", re.I)


def parse_packet(text):
    """Extract Ethernet and VLAN fields from Wireshark's visible packet tree."""
    lines = text.splitlines()
    sections = []
    current = None
    payload_header = None
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        indent = len(line) - len(line.lstrip())
        if ETHERNET_HEADER.match(stripped) or VLAN_HEADER.match(stripped):
            current = {"header": stripped, "indent": indent, "fields": {}}
            sections.append(current)
        elif current is not None and indent > current["indent"]:
            key, separator, value = stripped.partition(":")
            if separator:
                # Wireshark prefixes bit fields with a binary mask and " = ".
                mask, equals, field_name = key.partition(" = ")
                if equals and re.fullmatch(r"[.01 ]+", mask):
                    key = field_name
                current["fields"].setdefault(key.strip().lower(), value.strip())
        elif current is not None:
            payload_header = stripped
            break
        else:
            current = None

    ethernet = next((section for section in sections if ETHERNET_HEADER.match(section["header"])), None)
    if ethernet is None:
        raise ValueError(
            "No Ethernet packet details found. Copy the expanded packet details "
            "from a packet captured on an Ethernet interface."
        )

    # Only VLAN sections after this Ethernet header belong to this frame.
    start = sections.index(ethernet)
    vlans = []
    for section in sections[start + 1:]:
        if ETHERNET_HEADER.match(section["header"]):
            break
        vlans.append(section)

    fields = ethernet["fields"]
    header = ethernet["header"]
    addresses = {}
    for name, value in re.findall(r"\b(Src|Dst):\s*(.*?)(?=,\s*(?:Src|Dst):|$)", header, re.I):
        match = MAC_ADDRESS.search(value)
        if match:
            addresses[name.lower()] = match.group()

    destination = fields.get("destination", addresses.get("dst", "Not shown"))
    source = fields.get("source", addresses.get("src", "Not shown"))
    if destination == "Not shown" and source == "Not shown":
        raise ValueError(
            "Ethernet addresses were not found. Expand the Ethernet section "
            "in Wireshark and copy all visible packet details."
        )

    result = [
        ("Destination", "6 bytes", destination),
        ("Source", "6 bytes", source),
    ]
    previous_type = fields.get("type", "Not shown")
    final_fields = fields
    for vlan in vlans:
        vlan_fields = vlan["fields"]
        details = ["TPID: " + previous_type]
        for key, label in (
            ("priority", "Priority"),
            ("dei", "Drop eligible"),
            ("drop eligible indicator", "Drop eligible"),
            ("cfi", "CFI"),
            ("id", "VLAN ID"),
        ):
            if key in vlan_fields:
                details.append(label + ": " + vlan_fields[key])
        result.append(("VLAN tag", "4 bytes", "\n".join(details)))
        previous_type = vlan_fields.get("type", "Not shown")
        final_fields = vlan_fields

    if "length" in final_fields:
        result.append(("Length", "2 bytes", final_fields["length"]))
    else:
        result.append(("Type / Length", "2 bytes", previous_type))

    data = payload_header if payload_header else "Not shown in copied details"
    result.append(("Data", "variable", data))
    padding = fields.get("padding")
    result.append(("Padding", "if present", padding if padding else "Not shown in copied details"))
    fcs = fields.get("frame check sequence", fields.get("fcs"))
    result.append(("FCS", "4 bytes, if captured", fcs if fcs else "Not shown in copied details"))
    return result


class EthernetViewer:
    def __init__(self, root):
        self.root = root
        root.title("Wireshark Ethernet Frame Viewer")
        root.geometry("1100x700")
        root.minsize(650, 500)

        container = ttk.Frame(root, padding=12)
        container.pack(fill="both", expand=True)
        ttk.Label(container, text="Wireshark Ethernet Frame Viewer", font=("TkDefaultFont", 16, "bold")).pack(anchor="w")
        ttk.Label(
            container,
            text="Expand Ethernet and any VLAN sections in Wireshark, then copy all visible packet details and paste below.",
            wraplength=1000,
        ).pack(anchor="w", pady=(4, 8))

        self.input = scrolledtext.ScrolledText(container, height=12, wrap="none")
        self.input.pack(fill="both", expand=True)
        buttons = ttk.Frame(container)
        buttons.pack(fill="x", pady=8)
        ttk.Button(buttons, text="Show frame", command=self.show_frame).pack(side="left")
        ttk.Button(buttons, text="Clear", command=self.clear).pack(side="left", padx=8)
        ttk.Label(container, text="Ethernet frame (field widths are not to scale)", font=("TkDefaultFont", 11, "bold")).pack(anchor="w")

        diagram = ttk.Frame(container)
        diagram.pack(fill="x", pady=(6, 0))
        self.canvas = tk.Canvas(diagram, height=210, background="white", highlightthickness=1, highlightbackground="#aab4bf")
        scroll = ttk.Scrollbar(diagram, orient="horizontal", command=self.canvas.xview)
        self.canvas.configure(xscrollcommand=scroll.set)
        self.canvas.pack(fill="x")
        scroll.pack(fill="x")
        ttk.Label(
            container,
            text="Preamble and start-frame delimiter are normally not captured. "
                 "FCS and padding may also be absent; unavailable does not mean absent on the wire. "
                 "Long values are shortened; see the copied details for the full text.",
            wraplength=1000,
        ).pack(anchor="w", pady=(8, 0))
        self.canvas.create_text(15, 20, anchor="nw", text="Paste packet details and select Show frame.", fill="#52616e")

    def show_frame(self):
        try:
            fields = parse_packet(self.input.get("1.0", "end-1c"))
        except ValueError as error:
            self.canvas.delete("all")
            self.canvas.configure(scrollregion=(0, 0, 0, 0))
            messagebox.showerror("Cannot display frame", str(error), parent=self.root)
            return

        self.canvas.delete("all")
        width = 210
        for index, (name, size, value) in enumerate(fields):
            left = 10 + index * width
            if len(value) > 100:
                value = value[:97] + "..."
            self.canvas.create_rectangle(left, 15, left + width, 185, fill="#edf4fa", outline="#54718a", width=2)
            self.canvas.create_rectangle(left, 15, left + width, 62, fill="#285a78", outline="#54718a", width=2)
            self.canvas.create_text(left + width / 2, 25, text=name, fill="white", font=("TkDefaultFont", 11, "bold"), anchor="n")
            self.canvas.create_text(left + width / 2, 46, text=size, fill="white", font=("TkDefaultFont", 9), anchor="n")
            self.canvas.create_text(left + 10, 72, text=value, width=width - 20, anchor="nw", fill="#172b3a")
        self.canvas.configure(scrollregion=(0, 0, 20 + len(fields) * width, 210))
        self.canvas.xview_moveto(0)

    def clear(self):
        self.input.delete("1.0", "end")
        self.canvas.delete("all")
        self.canvas.configure(scrollregion=(0, 0, 0, 0))


def main():
    root = tk.Tk()
    EthernetViewer(root)
    root.mainloop()


if __name__ == "__main__":
    main()
