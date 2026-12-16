import serial
from parser import pars_gpgga

try:
    with serial.Serial("/dev/ttyUSB0", 9600, timeout=1) as ser:
        while True:
            raw = ser.readline().decode("ascii", errors="replace").strip()
            if not raw:
                continue
            result = pars_gpgga(raw)
            if result:
                print(result)
except serial.SerialException as e:
    print(f"Serial error: {e}")
except KeyboardInterrupt:
    print("Exiting...")
