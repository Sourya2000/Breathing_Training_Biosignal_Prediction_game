import serial
import threading
from core.offset_manager import OffsetManager
from constants.offset_type import OffsetType
from config import BAUD_RATE, NEED_CALIBRATION, SERIAL_PORT, TESTING

selected_port = None
selected_baud_rate = None
flow_rate = 0.0
volume = 0.0
serial_thread_active = False
serial_port = None

offset_manager = OffsetManager(offset_type=OffsetType.EMA)

def serial_reader():
    global flow_rate, volume, serial_port, serial_thread_active, selected_port, selected_baud_rate
    try:
        if selected_port is None or selected_baud_rate is None:
            if TESTING:
                selected_port = SERIAL_PORT
                selected_baud_rate = BAUD_RATE
            raise RuntimeError("No serial port and baud rate selected. Please select it from the settings page.")
        serial_port = serial.Serial(selected_port, selected_baud_rate)
        while serial_thread_active:
            try:
                if serial_port.in_waiting > 0:
                    line = serial_port.readline().decode('utf-8').strip()
                    if not line:
                        continue
                    if NEED_CALIBRATION:
                        flow_rate = offset_manager.modify(line)
                    else:
                        flow_rate = float(line)
                    volume += flow_rate * 0.01
            except UnicodeDecodeError:
                print("[Serial Warning] Invalid byte sequence received, skipping line.")
                continue
            except ValueError:
                print("[Serial Warning] Cannot convert line to float, skipping:", line)
                continue
        serial_port.close()
    except Exception as e:
        print("[Serial Error]", e)
        raise e
    finally:
        print("Serial thread stopping...")
        stop_serial_thread()

def start_serial_thread():
    global serial_thread_active, serial_port, selected_port
    if not serial_thread_active:
        serial_thread_active = True
        t = threading.Thread(target=serial_reader, daemon=True)
        t.start()
        print("Serial thread started.")
    else:
        print("Serial thread already running.")

def stop_serial_thread():
    global serial_thread_active, serial_port
    serial_thread_active = False
    if serial_port and serial_port.is_open:
        serial_port.close()
        serial_port = None
    print("Serial thread terminated.")

def stop_offset_sampling():
    offset_manager.stop_sampling()

def start_offset_sampling():
    offset_manager.start_sampling()
