import os
import json
from argparse import ArgumentParser
from urllib.request import urlopen, urlretrieve
from urllib.parse import urlencode
from urllib.error import URLError, HTTPError
from enum import Enum

prefix_str = "download.py: "
ip_address = "192.168.2.119"


class MediaTypes(Enum):
    IMAGE = 0
    VIDEO = 1


MEDIA_TYPE_STR = ["image", "video"]


def get_dirlist_url(media_type):
    params = {'media_type': media_type}
    return f"http://{ip_address}:82/cgi-bin/media.cgi/api/v1/getdirectories?" + urlencode(params)


def get_filelist_url(media_type, dir_path):
    params = {
        'media_type': str(media_type),
        'path': dir_path,
        'start': 0,
        'count': 999
    }
    return f"http://{ip_address}:82/cgi-bin/media.cgi/api/v1/getmedialist?" + urlencode(params)


def download_files(dest_dir):
    for media_type in [mt.value for mt in MediaTypes]:
        print(prefix_str + f"downloading {MEDIA_TYPE_STR[media_type]} files")

        dir_list_url = get_dirlist_url(media_type)
        with urlopen(dir_list_url) as get_dir_url:
            dir_dict = json.load(get_dir_url)

            if not dir_dict.get('success'):
                exit(prefix_str + "failed to get list of directories")

            dir_list = [
                d['path'] for d in dir_dict.get('data', {}).get('directories', [])
                if 'path' in d
            ]
            print(prefix_str + f"{len(dir_list)} directories")

            for dir_path in dir_list:
                filenames_url = get_filelist_url(media_type, dir_path)
                with urlopen(filenames_url) as get_filenames_url:
                    filename_dict = json.load(get_filenames_url)

                    if not filename_dict.get('success'):
                        exit(prefix_str + "failed to get list of files")

                    file_list = filename_dict.get('data', {}).get('list', [])
                    print(prefix_str + f"{len(file_list)} files")

                    for fileinfo in file_list:
                        if 'name' not in fileinfo or 'url' not in fileinfo:
                            continue
                        filename = fileinfo['name']
                        file_url = fileinfo['url'].replace("192.168.2.119", ip_address)

                        print(prefix_str + f"downloading {filename} from {file_url}")
                        dest_filename = os.path.join(dest_dir, filename)
                        try:
                            urlretrieve(file_url, dest_filename)
                        except (URLError, HTTPError) as e:
                            print(prefix_str + f"failed to download {filename}: {e}")


def main():
    parser = ArgumentParser(description="Download all images and videos from SIYI device.")
    parser.add_argument("-s", "--start-time", required=True, help="Start time for folder naming (e.g. 20250807_1130)")
    args = parser.parse_args()

    output_dir = os.path.join("Drone_surveillance", f"DS_{args.start_time}")
    os.makedirs(output_dir, exist_ok=True)

    download_files(output_dir)


if __name__ == "__main__":
    main()
    