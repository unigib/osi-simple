import unittest

from ethernet_viewer import parse_packet


class ParsePacketTests(unittest.TestCase):
    def test_ethernet_details_do_not_take_ip_addresses_as_mac_addresses(self):
        packet = """Frame 1: 74 bytes on wire
Ethernet II, Src: Vendor_33:44:55 (00:11:22:33:44:55), Dst: Vendor_aa:bb:cc (66:77:88:aa:bb:cc)
    Destination: Vendor_aa:bb:cc (66:77:88:aa:bb:cc)
    Source: Vendor_33:44:55 (00:11:22:33:44:55)
    Type: IPv4 (0x0800)
Internet Protocol Version 4, Src: 192.0.2.1, Dst: 192.0.2.2
    Source: 192.0.2.1
    Destination: 192.0.2.2
"""
        fields = dict((name, value) for name, _, value in parse_packet(packet))
        self.assertIn("66:77:88:aa:bb:cc", fields["Destination"])
        self.assertIn("00:11:22:33:44:55", fields["Source"])
        self.assertEqual(fields["Type / Length"], "IPv4 (0x0800)")
        self.assertIn("Internet Protocol Version 4", fields["Data"])
        self.assertEqual(fields["FCS"], "Not shown in copied details")

    def test_vlan_fields_and_captured_fcs(self):
        packet = """Ethernet II, Src: 00:11:22:33:44:55, Dst: 66:77:88:99:aa:bb
    Type: 802.1Q Virtual LAN (0x8100)
    Frame check sequence: 0x12345678 [unverified]
802.1Q Virtual LAN, PRI: 5, DEI: 0, ID: 123
    101. .... .... .... = Priority: Voice (5)
    ...0 .... .... .... = DEI: Ineligible (0)
    .... 0000 0111 1011 = ID: 123
    Type: IPv4 (0x0800)
Internet Protocol Version 4
"""
        fields = dict((name, value) for name, _, value in parse_packet(packet))
        self.assertIn("0x8100", fields["VLAN tag"])
        self.assertIn("VLAN ID: 123", fields["VLAN tag"])
        self.assertIn("Priority: Voice (5)", fields["VLAN tag"])
        self.assertEqual(fields["Type / Length"], "IPv4 (0x0800)")
        self.assertIn("0x12345678", fields["FCS"])

    def test_802_3_length_and_padding(self):
        packet = """IEEE 802.3 Ethernet
    Destination: 00:11:22:33:44:55
    Source: 66:77:88:99:aa:bb
    Length: 42
    Padding: 00000000
Logical-Link Control
"""
        fields = dict((name, value) for name, _, value in parse_packet(packet))
        self.assertEqual(fields["Length"], "42")
        self.assertEqual(fields["Padding"], "00000000")

    def test_rejects_non_ethernet_or_unexpanded_ethernet(self):
        for packet in ("Internet Protocol Version 4\n    Source: 192.0.2.1", "Ethernet II\n"):
            with self.subTest(packet=packet), self.assertRaises(ValueError):
                parse_packet(packet)

    def test_stacked_vlan_tags_keep_order(self):
        packet = """Ethernet II, Src: 00:11:22:33:44:55, Dst: 66:77:88:99:aa:bb
    Type: 802.1ad (0x88a8)
802.1ad Virtual LAN
    ID: 10
    Type: 802.1Q (0x8100)
802.1Q Virtual LAN
    ID: 20
    Type: IPv6 (0x86dd)
"""
        fields = parse_packet(packet)
        tags = [value for name, _, value in fields if name == "VLAN tag"]
        self.assertEqual(len(tags), 2)
        self.assertIn("0x88a8", tags[0])
        self.assertIn("VLAN ID: 10", tags[0])
        self.assertIn("0x8100", tags[1])
        self.assertIn("VLAN ID: 20", tags[1])
        self.assertEqual(fields[4][2], "IPv6 (0x86dd)")

    def test_tagged_802_3_length_and_unrelated_vlan(self):
        packet = """Ethernet II, Src: 00:11:22:33:44:55, Dst: 66:77:88:99:aa:bb
    Type: 802.1Q (0x8100)
802.1Q Virtual LAN
    ID: 20
    Length: 42
Logical-Link Control
802.1Q Virtual LAN
    ID: 30
"""
        fields = parse_packet(packet)
        self.assertEqual([value for name, _, value in fields if name == "Length"], ["42"])
        self.assertEqual(len([name for name, _, _ in fields if name == "VLAN tag"]), 1)
        self.assertEqual([value for name, _, value in fields if name == "Data"], ["Logical-Link Control"])


if __name__ == "__main__":
    unittest.main()
