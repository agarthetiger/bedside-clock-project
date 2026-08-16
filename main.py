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

import socket
import struct
import time
import ujson
import urequests
import utime
from machine import Pin, SPI

# Local imports
import secrets
import wifi

from epd_setup import epd
from writer import Writer

# Fonts
import cpmono_60_clock as time_font
import cpmono_30_full as date_font

DAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Err']
MONTHS = ['err', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
NTP_DELTA = 2208988800
NTP_HOST = "uk.pool.ntp.org"
TIME_API =  'https://time.now/developer/api/timezone/Europe/London'
# Example response
# {
#   "abbreviation": "BST",
#   "client_ip": "145.40.186.221",
#   "datetime": "2026-08-16T13:24:28.836377+01:00",
#   "day_of_week": 0, // Sunday = 0, Saturday = 6
#   "day_of_year": 228,
#   "dst": true,
#   "dst_from": null,
#   "dst_offset": 3600,
#   "dst_until": null,
#   "raw_offset": 0,
#   "timezone": "Europe/London",
#   "unixtime": 1786883068,
#   "utc_datetime": "2026-08-16T12:24:28.836434Z",
#   "utc_offset": "+01:00",
#   "week_number": 33
# }

day_of_week = 0
dst_offset = False

def initialise_rtc():
    # Get the external time reference
    NTP_QUERY = bytearray(48)
    NTP_QUERY[0] = 0x1B
    addr = socket.getaddrinfo(NTP_HOST, 123)[0][-1]
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.settimeout(1)
        res = s.sendto(NTP_QUERY, addr)
        msg = s.recv(48)
    finally:
        s.close()

    #Set our internal time
    val = struct.unpack("!I", msg[40:44])[0]
    tm = val - NTP_DELTA    
    t = time.gmtime(tm)
    rtc.datetime((t[0],t[1],t[2],t[6]+1,t[3],t[4],t[5],0))


def get_time_now():
    # Make the API request
    response = urequests.get(TIME_API)
    data = ujson.loads(response.text)
    response.close()
    return data


def get_utc_offset():
    data = get_time_now()
    return data['utc_offset']
    
    
def update_day_of_week():
    global day_of_week
    # Saturday is day_of_week = 6, TODO check on Sunday to see whether it returns 7 or 0.
    data = get_time_now()
    day_of_week = data['day_of_week']


def update_dst():
    # Check for DST adjustment and set global variable if required
    # NTP does not include any automatic daylight savings time
    # adjustments on a Pico so this has to be done explicitly.
    global dst_offset
    utc_offset = get_utc_offset()
    if "+01:00" == utc_offset:
        dst_offset = True
    else:
        dst_offset = False
        

def main():
    global dst_offset
    global day_of_week
    
    # Full screen clear before starting clock routine
    epd.set_full(True)
    epd.fill(0)
    epd.show()
    #epd.wait()
    utime.sleep(5)

    # Partial updated from here on
    epd.set_full(False)

    wri_time = Writer(epd, time_font, verbose=False)
    wri_time.set_clip(False, False, False)

    wri_date = Writer(epd, date_font, verbose=False)
    wri_date.set_clip(False, False, False)
    
    update_dst()
    update_day_of_week()

    refresh_counter = 0

    while True:
        timestamp=rtc.datetime()
        
        date_string="%04d-%02d-%02d"%(timestamp[0:3])
        year = timestamp[0]
        month = timestamp[1]
        day = timestamp[2]
        # print(date_string)
        # print(f"{year}, {month}, {day}")
        
        time_string="%02d:%02d:%02d"%(timestamp[4:7])
        hours = f"{timestamp[4]:02d}"
        if dst_offset:
            if "23" == hours:
                hours = "00"
            else:
                hours = "%02d"%(int(hours) + 1)
                
        minutes = f"{timestamp[5]:02d}"
        seconds = timestamp[6]
        # print(time_string)
        # print(f"{hours}h {minutes}min {seconds}s")

        top_y_offset = 10
        left_x_offset = 12
        separator_x_offset = left_x_offset + 110
        minutes_x_offset = separator_x_offset + 50
        date_x_offset = 15
        date_y_offset = 90
        Writer.set_textpos(epd, top_y_offset, left_x_offset)  # verbose = False to suppress console output
        wri_time.printstring(hours)

        Writer.set_textpos(epd, top_y_offset, separator_x_offset)  # verbose = False to suppress console output
        wri_time.printstring(':')
        
        Writer.set_textpos(epd, top_y_offset, minutes_x_offset )  # verbose = False to suppress console output
        wri_time.printstring(minutes)
        
        Writer.set_textpos(epd, date_y_offset, date_x_offset)  # verbose = False to suppress console output
        wri_date.printstring(f"{DAYS[day_of_week]} {day} {MONTHS[month]} {year}")
        epd.show()

        if refresh_counter < 60:
            # Get rid of ghosting on the display by updating more 
            # frequently for the first couple of mins after startup
            utime.sleep(2)
            refresh_counter += 1
        else:
            utime.sleep(60)

        if "00" == minutes:
            # Every hour, on the hour
            # Check NTP
            pass

        if ("00" == minutes) and ("03" == hours):
            # 03:00 every day
            # Check for DST
            update_dst()

        if ("01" == minutes) and ("00" == hours):
            # 00:01 every day
            # Check for day of week
            update_day_of_week()
            pass

        


wlan = wifi.init(secrets.secrets['ssid'], secrets.secrets['password'])
rtc = machine.RTC()
initialise_rtc()
main()
