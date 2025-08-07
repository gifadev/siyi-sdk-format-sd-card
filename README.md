# SIYI Camera Control SDK (Python)

This Python module enables basic control of a SIYI camera over UDP, including:

* Formatting the SD card
* Setting UTC time (with timezone adjustment for Asia/Jakarta)

---

## Features

* SIYI command message construction and CRC validation
* UDP socket communication with the camera
* CLI interface to trigger SD card formatting or set camera time

---

## Requirements

* Python 3.9+
* OS with timezone support (`zoneinfo` is used)

---

## Installation

No installation needed. Just clone and run:

```bash
python siyi_control.py -f 
python siyi_control.py -t
```

---

## Usage

### Format SD Card

```bash
python siyi_control.py --format
```

Sends the format SD card command to the camera.

### Set Time to Asia/Jakarta

```bash
python siyi_control.py --time
```

Calculates the current timestamp in Asia/Jakarta timezone and sends it to the camera.

---

## Code Structure

* `crc16()` and `crc16_str_swap()`: CRC-16 CCITT calculation
* `SIYIMESSAGE`: Responsible for building and decoding messages
* `SIYISDK`: Handles socket connection, message sending/receiving, and parsing
* `main()`: CLI entry point using `argparse`

---

## Default Camera Configuration

* IP Address: `192.168.144.25`
* Port: `37260`

Modify these values in the `SIYISDK` constructor if your camera uses a different IP/port.

---

## Notes

* CRC is swapped according to SIYI SDK byte order requirements
* Message construction and parsing follows SIYI's SDK protocol structure
* Handles ACK for `SET_UTC_TIME`

---

## License

MIT

---

## Author

Gisna Fauzian Dermawan
