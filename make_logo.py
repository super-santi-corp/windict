from PIL import Image
from sys import argv, stderr, exit

filename = argv[1]

if not filename or filename == "":
    print('ERROR: Logo not found or not specified.', file=stderr)
    exit(1)

img = Image.open(filename)
img.save('bildo.ico', format = "ICO", sizes = [
    (16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)
])