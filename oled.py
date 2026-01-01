from luma.core.interface.serial import i2c
from luma.oled.device import sh1106
from PIL import ImageDraw, ImageFont, Image
import psutil, socket, time

serial = i2c(port=1, address=0x3C)
device = sh1106(serial)

font = ImageFont.load_default()

def get_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except:
        ip = "No IP"
    s.close()
    return ip

while True:
    image = Image.new("1", device.size)
    draw = ImageDraw.Draw(image)

    cpu = psutil.cpu_percent()
    mem = psutil.virtual_memory().percent
    temp = psutil.sensors_temperatures().get('cpu_thermal', [{'current': 0}])[0]['current']
    ip = get_ip()

    draw.text((0, 0), f"IP: {ip}", font=font, fill=255)
    draw.text((0, 16), f"CPU: {cpu:.1f}%", font=font, fill=255)
    draw.text((0, 32), f"Temp: {temp:.1f}�C", font=font, fill=255)
    draw.text((0, 48), f"RAM: {mem:.1f}%", font=font, fill=255)

    device.display(image)
    time.sleep(1)
