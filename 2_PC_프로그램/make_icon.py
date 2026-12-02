"""app.ico 만들기 (exe 아이콘)"""
import struct
import calendar_server as cs

png = cs.png_icon(256)
ico = struct.pack("<HHH", 0, 1, 1) + struct.pack("<BBBBHHII", 0, 0, 0, 0, 1, 32, len(png), 22) + png
with open("app.ico", "wb") as fh:
    fh.write(ico)
print("app.ico 를 만들었어요")
