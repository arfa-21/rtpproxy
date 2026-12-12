#!/usr/bin/env python3
# One-shot RTP/RTCP sender for the recording.singlefile_mixed test.
#
# Usage: sendrtp.py <fam> <dstport> <nrtp> <nrtcp> <seqstart>
#
# Binds a UDP socket on the loopback of family <fam> (4 or 6), sends
# <nrtp> RTP packets to <dstport> and <nrtcp> RTCP packets to
# <dstport> + 1, with RTP sequence numbers starting at <seqstart>.
import socket
import struct
import sys
import time

SSRC = 0x12345678
RTP_LEN = 12 + 60  # 12-byte RTP header + 60 bytes of payload.


def main(argv):
    fam = int(argv[1])
    dstport = int(argv[2])
    nrtp = int(argv[3])
    nrtcp = int(argv[4])
    seqstart = int(argv[5])
    af = socket.AF_INET if fam == 4 else socket.AF_INET6
    laddr = '127.0.0.1' if fam == 4 else '::1'
    s = socket.socket(af, socket.SOCK_DGRAM)
    s.bind((laddr, 0))
    for i in range(nrtp):
        seq = seqstart + i
        # 12-byte RTP header, PT 0 (PCMU), fixed ssrc.
        h = struct.pack('>BBHII', 0x80, 0, seq, seq * 160, SSRC)
        s.sendto(h + b'\x01' * 60, (laddr, dstport))
    # Let the proxy settle (in particular re-homing any far RTCP remote)
    # before the RTCP packets arrive.
    time.sleep(0.2)
    for i in range(nrtcp):
        # 28-byte RTCP SR: 8-byte header (version 2, PT 200, length 6
        # 32-bit words not counting the first word, ssrc) + 20-byte SR
        # body (ntp_msw, ntp_lsw, rtp_ts, pkt_cnt, octet_cnt).
        out = struct.pack('>BBHI', 0x80, 200, 6, SSRC)
        out += struct.pack('>IIIII', SSRC, 0, SSRC, i, i * RTP_LEN)
        s.sendto(out, (laddr, dstport + 1))
    s.close()
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
