import glob
import pygame
import threading
import serial
import serial.tools.list_ports
import core.serial_reader as sr
from ui.widgets import Button, TextInput, DropDown, TextOutput
from config import *

# Serial Communication Setup
serial_thread = None
serial_running = False
serial_port = None
serial_output = TextOutput()
serial_input = TextInput("message interval in ms")

# UI Components
send_button = Button("Send", (0, 0), FONT_SMALL, WHITE, WHITE, bg_color=LIGHT_BLUE, hover_bg=DARK_BLUE, rounded=True)
start_serial_button = Button("Start Serial", (0, 0), FONT_SMALL, WHITE, WHITE, bg_color=LIGHT_BLUE, hover_bg=DARK_BLUE, rounded=True, width=200)
refresh_button = Button("Refresh COMs", (0, 0), FONT_SMALL, WHITE, WHITE, bg_color=LIGHT_BLUE, hover_bg=DARK_BLUE, rounded=True, width=200)

com_selector = None
baud_selector = None
BAUD_RATES =  ["9600", "19200", "38400", "57600", "115200"]


def get_com_ports():
    # List all available serial ports
    ports = [port.device for port in serial.tools.list_ports.comports()]
    # For linux, also include /dev/ttyUSB* ports
    usb_ports = glob.glob('/dev/ttyUSB*')
    if usb_ports:
        return [*usb_ports, *ports]
    return ports

def start_serial_reader():
    global serial_running, serial_port, serial_output
    baud = int(baud_selector.get_selected())
    port = com_selector.get_selected()
    try:
        # Set values to the main game serial reader
        sr.selected_port = port
        sr.selected_baud_rate = baud
        print(f"[Settings] Starting serial on {port} at {baud} baud.")

        serial_port = serial.Serial(port, baud, timeout=1)
        serial_running = True
        while serial_running:
            try:
                if serial_port.in_waiting > 0:
                    line = serial_port.readline().decode(errors="ignore").strip()
                    if line:
                        serial_output.add_line(line)
            except UnicodeDecodeError:
                print("[Serial Warning] Invalid byte sequence received, skipping line.")
                continue
            except ValueError:
                print("[Serial Warning] Cannot convert line to float, skipping:", line)
                continue
    except Exception as e:
        serial_output.add_line(f"Error: {e}")
    finally:
        if serial_port:
            serial_port.close()
        serial_running = False

def stop_serial_reader():
    global serial_running, serial_port, serial_thread, start_serial_button

    serial_running = False
    if serial_port and getattr(serial_port, "is_open", False):
        try:
            serial_port.close()
        except Exception:
            pass
    try:
        if serial_thread and serial_thread.is_alive():
            serial_thread.join(timeout=0.5)
    except Exception:
        pass

    try:
        start_serial_button.text = "Start Serial"
    except Exception:
        pass


def draw_serial_section(surface, width, height):
    global com_selector, baud_selector
    dropups_expanded = []
    y = lambda r: int(height * r)
    padding_x = 30
    line_spacing = 15
    element_height = 40
    element_width = 200

    # Initialize dropdowns once
    if not com_selector or not baud_selector:
        com_selector = DropDown(get_com_ports())
        baud_selector = DropDown(BAUD_RATES, selected_index=0)

    current_y = y(0.10)

    # COM dropdown
    com_pos = (padding_x, current_y)
    com_selector.draw(surface, com_pos, FONT_SMALL)
    current_y += element_height + line_spacing

    # Baud rate dropdown
    baud_pos = (padding_x, current_y)
    baud_selector.draw(surface, baud_pos, FONT_SMALL)
    current_y += element_height + line_spacing

    # Buttons (aligned vertically)
    refresh_button.rect = pygame.Rect(padding_x, current_y, element_width, element_height)
    refresh_button.center = refresh_button.rect.center
    refresh_button.draw(surface)
    current_y += element_height + line_spacing

    start_serial_button.rect = pygame.Rect(padding_x, current_y, element_width, element_height)
    start_serial_button.center = start_serial_button.rect.center
    start_serial_button.draw(surface)

    # ---- RIGHT SIDE UI ----
    output_rect = pygame.Rect(width // 3 + 20, 60, width * 2 / 3 - 40, height * 2 / 3 - 60)
    serial_output.draw(surface, output_rect, FONT_SMALL)

    # Input box
    input_rect = pygame.Rect(output_rect.left, output_rect.bottom + 10, output_rect.width, 30)
    serial_input.draw(surface, input_rect, FONT_SMALL)

    # Send button
    send_button.center = (output_rect.right - 60, height - 40)
    send_button.draw(surface)

    # ---- DropDowns drawn last to stay on top ----
    if com_selector.expanded:
        dropups_expanded.append((com_selector, com_pos))
    if baud_selector.expanded:
        dropups_expanded.append((baud_selector, baud_pos))

    for dropdown, pos in dropups_expanded:
        dropdown.draw(surface, pos, FONT_SMALL)


def handle_serial_events(event):
    global serial_thread, serial_running, serial_port

    # Handle dropdowns first — prevent interaction with buttons if open
    if com_selector.expanded or baud_selector.expanded:
        com_selector.handle_event(event)
        baud_selector.handle_event(event)
        return

    # Standard input/button handling
    serial_input.handle_event(event)
    com_selector.handle_event(event)
    baud_selector.handle_event(event)

    if event.type == pygame.MOUSEWHEEL:
        com_selector.handle_event(event)
        baud_selector.handle_event(event)

    if refresh_button.is_clicked(event):
        com_selector.options = get_com_ports()
        com_selector.selected_index = 0

    if start_serial_button.is_clicked(event):
        if not serial_running:
            # Start serial connection
            serial_thread = threading.Thread(target=start_serial_reader, daemon=True)
            serial_thread.start()
            start_serial_button.text = "Stop Serial"
        else:
            # Stop serial connection
            serial_running = False
            if serial_port and serial_port.is_open:
                serial_port.close()
            start_serial_button.text = "Start Serial"

    if send_button.is_clicked(event):
        if serial_running and serial_port:
            try:
                serial_port.write((serial_input.text + '\n').encode())
                serial_output.add_line(f"Sent: {serial_input.text}")
                serial_input.text = ""
            except Exception as e:
                serial_output.add_line(f"Send Error: {e}")
