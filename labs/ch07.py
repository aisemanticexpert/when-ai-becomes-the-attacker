# Loopback only: a one-shot TCP connection with a bounded message.
import socket
from threading import Thread

with socket.socket() as server:
    server.bind(('127.0.0.1', 0))
    server.listen(1)
    server.settimeout(3)
    port = server.getsockname()[1]
    def serve():
        conn, _ = server.accept()
        with conn:
            conn.settimeout(3)
            conn.sendall(b'OK\n')
    worker = Thread(target=serve)
    worker.start()
    with socket.create_connection(('127.0.0.1', port), timeout=3) as client:
        with client.makefile('rb') as stream:
            reply = stream.readline(32)
    worker.join()
    assert reply == b'OK\n'
    print(reply.decode().strip())
