# Creating custom fonts for an e-paper display and micropython

These custom fonts are for an e-paper display.

## Steps

```shell
# Install from pypi.org
$ pip install font_to_py
# Generate font from local .ttf file. See https://github.com/peterhinch/micropython-font-to-py/blob/master/FONT_TO_PY.md for options.
$ font_to_py.py ./Bazooka-Regular/bazooka.ttf 54 bazooka_40_clock.py --fixed -c "1234567890:.-"
```

Note: The -c option may be used to reduce the size of the font file by limiting the character set. If the font file is frozen as bytecode this will not reduce RAM usage but it will conserve flash. The integer is the target font size in pixels.

See https://github.com/peterhinch/micropython-font-to-py/blob/master/FONT_TO_PY.md#5-binary-font-files if the resulting font files are too large for the available storage. 

# References

* https://github.com/peterhinch/micropython-font-to-py/blob/master/FONT_TO_PY.md - Create custom fonts for micropython with python
