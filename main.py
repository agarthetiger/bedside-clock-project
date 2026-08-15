# *****************************************************************************
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documnetation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to  whom the Software is
# furished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS OR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.
# 
# For Raspberry Pico, not Pico 2. Code for smaller RAM but NTP/RTC functionality.
# 
# *****************************************************************************
from utime import sleep

import secrets
import wifi

from e_paper_display import EPD_2in9_Landscape, EPD_HEIGHT, EPD_WIDTH

BLACK = 0x00
WHITE = 0xff

NTP_URL = 'uk.pool.ntp.org'

display_time = '--:--'

def display_msg(epd, msg):
    epd.fill_rect(220, 60, 10, 10, WHITE)
    epd.text(msg, 222, 62, BLACK)
    epd.display_partial(epd.buffer)

epd = EPD_2in9_Landscape()
epd.clear(WHITE)
epd.fill(WHITE)

display_msg(epd, f'Connecting to WiFi {secrets.secrets['ssid']}')
wlan = wifi.init(secrets.secrets['ssid'], secrets.secrets['password'])
display_msg(epd, 'WiFi connected')

# Set the initial time from an appropriate ntp server for Farnborough, Hampshire, UK
# ...

# Draw the outline for the time to be displayed in

border_inset = 5
# (framebuf) rect (x, y, width, height, colour [, fill]) Default 1 pixel line width
epd.rect(border_inset, border_inset, EPD_WIDTH - 2 * border_inset, EPD_HEIGHT - 2 * border_inset, BLACK)
epd.display_base(epd.buffer)

try:
    # Loop forever, we're a clock after all
    while True:
        # check the time, update the display appropriately the time to the nearest minute has changed
        current_time = get_rtc_time()
        if display_time != current_time:
            display_time = current_time
            update_screen(current_time)

        # check for wifi, check ntp every hour
        

        # check the local weather forecast for the next hour/day (somehow, tbd) 

        # Pause until the next time to do something
        sleep(1)

except Exception as e:
    print('Error occurred: ', e)
except KeyboardInterrupt:
    print('Program Interrupted by the user')
finally:
    epd.init()
    epd.clear(0xff)
    epd.delay_ms(2000)
    epd.sleep()
