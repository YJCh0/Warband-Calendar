"""Build app.ico (exe icon)"""
import struct
import calendar_server as cs

png = cs.png_icon(256)
ico = struct.pack("<HHH", 0, 1, 1) + struct.pack("<BBBBHHII", 0, 0, 0, 0, 1, 32, len(png), 22) + png
with open("app.ico", "wb") as fh:
    fh.write(ico)
print("app.ico created")
