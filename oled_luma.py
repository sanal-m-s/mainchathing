from luma.core.interface.serial import i2c
from luma.oled.device import sh1106
from PIL import Image, ImageDraw, ImageFont
import psutil
import socket
import subprocess
import time

# --- OLED Setup ---
serial = i2c(port=1, address=0x3C)
device = sh1106(serial)

# --- Font Setup ---
font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
font_text = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)

def get_ip_address():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = "No IP"
    finally:
        s.close()
    return ip

def get_wifi_name():
    import subprocess
    try:
        ssid = subprocess.check_output(["/usr/sbin/iwgetid", "-r"], stderr=subprocess.DEVNULL).decode().strip()
        return ssid if ssid else "No WiFi"
    except Exception:
        return "No WiFi"



def get_cpu_temp():
    temps = psutil.sensors_temperatures()
    key = next((k for k in temps.keys() if 'cpu' in k.lower() or 'soc' in k.lower()), None)
    if key and temps[key]:
        return temps[key][0].current
    return 0.0

while True:
    # Gather system data
    wifi = get_wifi_name()
    ip = get_ip_address()
    cpu = psutil.cpu_percent()
    mem = psutil.virtual_memory().percent
    temp = get_cpu_temp()

    # Create new image
    image = Image.new("1", (device.width, device.height))
    draw = ImageDraw.Draw(image)

    # Draw data line by line
    draw.text((0, 0), f"{wifi}", font=font_text, fill=255)
    draw.text((0, 16), f"IP: {ip}", font=font_text, fill=255)
    draw.text((0, 32), f"CPU: {cpu:.0f}%", font=font_title, fill=255)
    draw.text((80, 32), f"T:{temp:.1f}�C", font=font_title, fill=255)
    draw.text((0, 50), f"RAM: {mem:.0f}%", font=font_title, fill=255)

    # Send to display
    device.display(image)

    time.sleep(2)
