# Embedded Test Assignment

## Залежності (для завдань 1 і 2)
```bash
pip install -r requirements.txt
```

## Завдання 1 — UART + парсинг GPS
```bash
python3 task1_gps/gps_reader.py
```

## Завдання 2 — Стрімінг відео (HTTP MJPEG)
Обрано HTTP MJPEG на стандартному `http.server` + OpenCV: мінімум залежностей, перегляд у будь-якому браузері та постійний перезапис одного кадру без накопичення в RAM.
```bash
python3 task2_video/video.py
# Відкрити у браузері: http://localhost:8080
```

## Завдання 3 — ROS2-нода з UART
```bash
cd task3_ros2 && colcon build
source install/setup.bash
ros2 run gps_uart_pkg gps_node --ros-args -p port:=/dev/ttyUSB0
```
Перевірка топіка:
```bash
ros2 topic echo /gps_position
```
