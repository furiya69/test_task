import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import cv2

DEVICE = 0 if os.name == "nt" else "/dev/video0"
PORT = 8080

lock = threading.Lock()
latest_frame = None
running = True


def capture_loop():
    global latest_frame

    while running:
        cap = cv2.VideoCapture(DEVICE)
        if not cap.isOpened():
            print(f"Не вдалося відкрити камеру {DEVICE}, повтор через 2 с...")
            time.sleep(2)
            continue

        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        cap.set(cv2.CAP_PROP_FPS, 30)
        print(f"Камеру {DEVICE} відкрито")

        frames = 0
        start_time = time.time()

        try:
            while running:
                ok, frame = cap.read()
                if not ok:
                    print("Збій читання кадру, перепідключення...")
                    break

                ok, jpg = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
                if ok:
                    with lock:
                        latest_frame = jpg.tobytes()

                frames += 1
                now = time.time()
                if now - start_time >= 5:
                    print(f"FPS: {frames / (now - start_time):.1f}")
                    frames = 0
                    start_time = now
        finally:
            cap.release()


class StreamHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            html = (
                b"<html><body style='margin:0;background:#111;text-align:center'>"
                b"<img src='/stream' style='max-width:100%;height:auto'>"
                b"</body></html>"
            )
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
            return

        if self.path != "/stream":
            self.send_error(404)
            return

        self.send_response(200)
        self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=frame")
        self.end_headers()

        while running:
            with lock:
                frame = latest_frame

            if frame is None:
                time.sleep(0.05)
                continue

            header = (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n"
                b"Content-Length: " + str(len(frame)).encode() + b"\r\n\r\n"
            )
            try:
                self.wfile.write(header + frame + b"\r\n")
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                break

            time.sleep(1 / 30)


if __name__ == "__main__":
    t = threading.Thread(target=capture_loop, daemon=True)
    t.start()

    server = ThreadingHTTPServer(("0.0.0.0", PORT), StreamHandler)
    print(f"Сервер запущено: http://localhost:{PORT}")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nЗупинка сервера...")
    finally:
        running = False
        server.server_close()
