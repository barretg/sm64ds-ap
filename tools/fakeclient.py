#!/usr/bin/env python3
"""Stand-in AP client for headless mod tests. usage: fakeclient.py PORT SECONDS name[:index]=value ... [!RAW_LINE ...]"""
import socket, sys, time
s = socket.create_server(('127.0.0.1', int(sys.argv[1]))); end = time.time() + int(sys.argv[2]); s.settimeout(1); c = None; buf = b''
while time.time() < end:
    try:
        if not c:
            c, _ = s.accept(); c.settimeout(1)
            out = ''
            for a in [x for x in sys.argv[3:] if x[0] != '!']:
                k, v = a.split('='); n, _, i = k.partition(':'); out += f'V {n} {i or 0} {v}\n'
            raw = ''.join(x[1:].replace('_', ' ') + '\n' for x in sys.argv[3:] if x[0] == '!')
            c.sendall((out + 'GO\nM Hello from the client\n' + raw).encode())
        d = c.recv(4096)
        if not d: c = None; continue
        buf += d
        while b'\n' in buf: l, buf = buf.split(b'\n', 1); print('<-', l.decode(), flush=True)
    except (socket.timeout, TimeoutError): pass
    except OSError: c = None
