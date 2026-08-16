# bedside-clock-project

Raspberry Pico based bedside clock with an e-ink display

https://www.waveshare.com/wiki/Pico-ePaper-2.9

## Hardware

### RP2040 vs RP2350

The Raspberry Pico is based around the RP2040 chip, which includes hardware for a Real Time Clock (RTC). For displaying large fonts on an external e-paper display the larger memory of the Pico 2 may be beneficial, although the Pico 2 is built around the newer RP2350 chip which has many benefits but does not have the RTC hardware included with the previous generation Pico. However, code from the micropython [net.ntptime](https://github.com/micropython/micropython-lib/blob/master/micropython/net/ntptime/ntptime.py) may still be useful in retrieving the current ntp time.

* 150 MHz system clock, compared to the 133 MHz of the original Pico
* 520KB of RAM compared to the original 264KB
* On-board QSPI Flash memory has been doubled from 2MB to 4MB

### e-paper display

I've bought a [Waveshare 2.9 inch e-paper display HAT](https://www.waveshare.com/wiki/Pico-ePaper-2.9) for Raspberry Pico or Pico 2. Key specifications for this project are as follows.

* Resolution: 296 × 128 pixels
* Partial refresh time: 0.6s
* Full refresh time: 3s

Inicdentally this has a touch screen interface, which could replace physical buttons for things like setting an alarm or changing the display somehow. 

e-paper displays are not transparent, so any kind of illumination to see the time in the dark needs to be frontlit instead of backlit. Frontlit displays are available from [Good-Display](https://www.good-display.com/product/616.html) which can also include a touchscreen. I suspect a continuously lit frontlight would be too bright for me personally in a bedroom at night if it was illuminated all the time.

## Display functions on an e-paper display

### Text

By default, the framebuf method for [text](https://docs.micropython.org/en/v1.28.0/library/framebuf.html#drawing-text) uses an 8x8 pixel font which cannot be changed. In order to display text of a different size we'll need to use techniques like used [here](https://github.com/waveshareteam/Pico_ePaper_Code/blob/main/pythonNanoGui/demos/ePaper2in9_test_sync.py).

### Fonts

To display a digital clock we'll need a large font with all the digits `0123456789` and the character `:`. Fonts take up space on the device so limiting the characters may be necessary at this font/pixel size. Other bitmaps will hopefully be used for the weather symbols, plus for temperature display in degrees, humidity with `%` at a smaller font size. For debugging, the 8x8 font built into the micropython framebuf should hopefully suffice. It would also be possible to scale the font size at runtime from a smaller font, but that wouldn't produce as smooth edges as a larger font, so hopefully I have enough memory for this on a Pico 2 W. (Anti-aliased would be really nice, lets not get ahead of ourselves yet though and get the basic clock working and other potential problems, including unknown unknowns de-risked first.)

On the [Waveshare Wiki - Application Programming Interface](https://www.waveshare.com/wiki/Pico-ePaper-2.9#Application_Programming_Interface), under the C code description, it has methods for drawing individual characters and strings with 5 different font sizes, from 8px to 24px in 4px increments. The screenshots show the 24px font as 97KB, which is about 40% of the RAM on a Pico. I presume this could be smaller if this file only contained digits and not a full alphabet character set.

#### Font size

For a 296px wide screen, to fill the whole screen with numbers, I will start from a 40pt font (which is about 53px tall based on an online converter) and see how large the resulting file size is. I don't yet know what my font limit is, based on 520KB RAM. 

#### Free digital clock fonts

Completely unnecessary with an e-paper pixel display, however here are some free fonts to test with. 

* https://www.ffonts.net/alarm-clock.font


### Refreshing the screen

e-ink displays are not the best for full-screen updates in terms of speed or flickering. I'm thinking a partial update for the area with the digits is in order, maybe even adding some rectangles to give it more of a flip-over digit display so it may not look as weird when trying to update all digits at once and the top of each hour, especially for 10, 11, 12 and (0)1. An additional nice-to-have might be to add rectangle bars for each 10 second increment through a minute, or pie from a pie-chart like circle. Again, lets not get ahead of ourselves here. Start with the basic hour and minutes. This is supposed to be a (relaxing) bedside clock, not something which is measuring every second. 

# Credits

Credit to Peter Hinch who much of the work and source code for various font display came from. 

Also, shout out to the <a href="https://time.now">World Time API by Time.Now</a> which this project also calls out to for data such as the current DST and day of the week.

# References

* https://github.com/peterhinch/micropython-font-to-py/blob/master/FONT_TO_PY.md - Create custom fonts for micropython with python
* https://www.youtube.com/watch?v=AUsZhKd26A4 - What is ROMFS and how to use it
* https://thepihut.com/blogs/raspberry-pi-tutorials/advanced-text-with-micropython-on-raspberry-pi-pico-displays
* http://www.d3noob.org/2023/04/using-real-time-clock-rtc-with.html - Using an RTC from micropython (Raspberry Pico only)


# Work in progress

## Screen refresh and Partial updates

Code from https://github.com/waveshare/Pico_ePaper_Code/blob/master/python/Pico_ePaper-2.9.py is good for partial refresh. Need to figure out how to use this is an alternative font.

or

Code from https://github.com/peterhinch/micropython-nano-gui/blob/master/gui/demos/epd29_sync.py uses custom fonts but how to get it to perform a partial update. 

Layout of things on the screen especially when trying a partial update is also confusing. No developer tools like when testing out css.

Note there can be some ghosting of previous black pixels turned white, which is present until a full refresh. To start with, just update the whole screen once per minute, keep it simple for now.

Full screen updates don't seem to seamlessly switch back to partial updates with the waveshare driver code. With partial updates the time updated without any flicker which was nice, but the screen didn't always start off clear. Adding a set_full() method to toggle to the full or partial update doesn't switch as seamlessly as you'd expect. Setting the full (refresh) to false on initialisation, then set it to true to clear the display and back to false for partial updates of a mono-spaced font works ok. There is still some ghosting on startup but that clears after a minute or so of the clock running, which is fine for normal use. 

## To Do

### Must

* Error handling (for WiFi and in general). Add some display to the screen to show we don't have a successful network connection, and an automatic retry-backoff on reconnecting to the Wifi and also to fetch data from endpoints.
* Test with a Pico as well as a Pico 2, as the Pico has an RTC built-in which the Pico 2 does not.

### Should

* Add icons and data for the current day's weather forecast, from some yet-to-be-determined free weather api. 
* Change to the following day's forecast sometime in the evening.
* Add segment(s) for every 10/15 seconds passing, after working out the screen update "cost" of the extra refreshes.
* Check for continued time running without a WiFi connection after an initial connection. Ditto for the day rollover to the next day of the week (possibly month too but lower priority, not worth checking for the year.)

### Could

* Update screen display code to be cleaner with less options like word wrapping lines which does unintuitive-to-me things to the layout when not configured correctly.  
* Add WiFi connecting message/screen.
* Add WiFi icon for if/when this loses wifi connection or has any network errors on getting NTP/Time.now. After setting up NTP, would anything fail or need error handling later on? How much does the Pico 2 drift without built-in NTP support?
* Add icon for whether powered, or on battery, can I tell with the Lipo shim if the battery is charging? I'd hope so.
* Add an alarm.
* Add a battery percentage indicator when running off battery power.
* Add a button (or touchscreen input?) to switch display to show WiFi details, SSID, connection strength, IP and MAC address.


### DST adjustment
Get time from time.now API, `curl https://time.now/developer/api/timezone/Europe/London | jq .`

https://timeapi.world/examples and https://rapidapi.com/sleeyax/api/world-time-api3 is also an option, which also returns the `dst_from` and `dst_until` values, not that I need them at the moment.
