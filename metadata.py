from PIL import Image
from PIL.ExifTags import TAGS

def print_exif(path):
    img = Image.open(path)
    exif = img._getexif()
    if not exif:
        print("Tidak ada metadata EXIF")
        return

    for tag_id, value in exif.items():
        tag = TAGS.get(tag_id, tag_id)
        print(f"{tag:25}: {value}")

if __name__ == "__main__":
    # ganti dengan path file foto-mu
    print_exif("IMG_0004.jpg")