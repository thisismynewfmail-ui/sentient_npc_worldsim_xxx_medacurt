# the panel's head gauge and rows as the server sends them for a woman just put in (cwd = tree)
import sys, json
sys.path[:0] = ['.', 'tests']
import re
src = open('tools/hollow_devices_gallery.mjs').read()
i = src.find('panel_spec')
print(src[max(0, i-2500):i+600])
