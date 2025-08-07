import argparse
import socket, logging, threading
from time import sleep, time
import logging
import sys
from time import time
from datetime import datetime
from zoneinfo import ZoneInfo

def crc16(data: bytes):
    table = [ 
        0x0000, 0x1021, 0x2042, 0x3063, 0x4084, 0x50A5, 0x60C6, 0x70E7, 0x8108, 0x9129, 0xA14A, 0xB16B, 0xC18C, 0xD1AD, 0xE1CE, 0xF1EF,
        0x1231, 0x0210, 0x3273, 0x2252, 0x52B5, 0x4294, 0x72F7, 0x62D6, 0x9339, 0x8318, 0xB37B, 0xA35A, 0xD3BD, 0xC39C, 0xF3FF, 0xE3DE,
        0x2462, 0x3443, 0x0420, 0x1401, 0x64E6, 0x74C7, 0x44A4, 0x5485, 0xA56A, 0xB54B, 0x8528, 0x9509, 0xE5EE, 0xF5CF, 0xC5AC, 0xD58D,
        0x3653, 0x2672, 0x1611, 0x0630, 0x76D7, 0x66F6, 0x5695, 0x46B4, 0xB75B, 0xA77A, 0x9719, 0x8738, 0xF7DF, 0xE7FE, 0xD79D, 0xC7BC,
        0x48C4, 0x58E5, 0x6886, 0x78A7, 0x0840, 0x1861, 0x2802, 0x3823, 0xC9CC, 0xD9ED, 0xE98E, 0xF9AF, 0x8948, 0x9969, 0xA90A, 0xB92B,
        0x5AF5, 0x4AD4, 0x7AB7, 0x6A96, 0x1A71, 0x0A50, 0x3A33, 0x2A12, 0xDBFD, 0xCBDC, 0xFBBF, 0xEB9E, 0x9B79, 0x8B58, 0xBB3B, 0xAB1A,
        0x6CA6, 0x7C87, 0x4CE4, 0x5CC5, 0x2C22, 0x3C03, 0x0C60, 0x1C41, 0xEDAE, 0xFD8F, 0xCDEC, 0xDDCD, 0xAD2A, 0xBD0B, 0x8D68, 0x9D49,
        0x7E97, 0x6EB6, 0x5ED5, 0x4EF4, 0x3E13, 0x2E32, 0x1E51, 0x0E70, 0xFF9F, 0xEFBE, 0xDFDD, 0xCFFC, 0xBF1B, 0xAF3A, 0x9F59, 0x8F78,
        0x9188, 0x81A9, 0xB1CA, 0xA1EB, 0xD10C, 0xC12D, 0xF14E, 0xE16F, 0x1080, 0x00A1, 0x30C2, 0x20E3, 0x5004, 0x4025, 0x7046, 0x6067,
        0x83B9, 0x9398, 0xA3FB, 0xB3DA, 0xC33D, 0xD31C, 0xE37F, 0xF35E, 0x02B1, 0x1290, 0x22F3, 0x32D2, 0x4235, 0x5214, 0x6277, 0x7256,
        0xB5EA, 0xA5CB, 0x95A8, 0x8589, 0xF56E, 0xE54F, 0xD52C, 0xC50D, 0x34E2, 0x24C3, 0x14A0, 0x0481, 0x7466, 0x6447, 0x5424, 0x4405,
        0xA7DB, 0xB7FA, 0x8799, 0x97B8, 0xE75F, 0xF77E, 0xC71D, 0xD73C, 0x26D3, 0x36F2, 0x0691, 0x16B0, 0x6657, 0x7676, 0x4615, 0x5634,
        0xD94C, 0xC96D, 0xF90E, 0xE92F, 0x99C8, 0x89E9, 0xB98A, 0xA9AB, 0x5844, 0x4865, 0x7806, 0x6827, 0x18C0, 0x08E1, 0x3882, 0x28A3,
        0xCB7D, 0xDB5C, 0xEB3F, 0xFB1E, 0x8BF9, 0x9BD8, 0xABBB, 0xBB9A, 0x4A75, 0x5A54, 0x6A37, 0x7A16, 0x0AF1, 0x1AD0, 0x2AB3, 0x3A92,
        0xFD2E, 0xED0F, 0xDD6C, 0xCD4D, 0xBDAA, 0xAD8B, 0x9DE8, 0x8DC9, 0x7C26, 0x6C07, 0x5C64, 0x4C45, 0x3CA2, 0x2C83, 0x1CE0, 0x0CC1,
        0xEF1F, 0xFF3E, 0xCF5D, 0xDF7C, 0xAF9B, 0xBFBA, 0x8FD9, 0x9FF8, 0x6E17, 0x7E36, 0x4E55, 0x5E74, 0x2E93, 0x3EB2, 0x0ED1, 0x1EF0
    ]
    
    crc = 0x0
    for byte in data:
        crc = ((crc<<8)&0xff00) ^ table[((crc>>8)&0xff)^byte]
    return crc & 0xffff

def crc16_str_swap(val: str):
    LOG_FORMAT='%(asctime)s [CRC16PYTHON::%(funcName)s] [%(levelname)s]:\t%(message)s'
    logging.basicConfig(format=LOG_FORMAT, level=logging.INFO)
    log = logging.getLogger(__name__)
    crc_str = ""
    if not isinstance(val, str):
        log.error("Message is not string")
        return crc_str
    b = bytes.fromhex(val)
    crc_int = crc16(b)
    crc_str = format(crc_int, 'x')

    # Just a sanity check:
    if len(crc_str)>4:
        crc_str='ffff'
        return crc_str

    # Make sure crc is 4 chatracters (2 for each byte) with swaped bytes
    if len(crc_str)==3:
        crc_str = "0"+crc_str
    if len(crc_str)==2:
        crc_str='00'+crc_str
    if len(crc_str)==1:
        crc_str='000'+crc_str

    # Reverse bytes, according to SIYI SDK
    low_byte = crc_str[2:]
    high_byte = crc_str[0:2]
    # swap bytes
    crc_str = low_byte+high_byte
    
    return(crc_str)

def toHex(intval, nbits):
    num_hex_chars = nbits // 4  
    h = format((intval + (1 << nbits)) % (1 << nbits), 'x')
    h = h.zfill(num_hex_chars)
    if len(h) > 2:
        h = ''.join([h[i:i+2] for i in range(0, len(h), 2)][::-1])

    return h

# --- SIYIMESSAGE + COMMAND ---
class COMMAND:
    FORMAT_SD_CARD = '48'
    SET_UTC_TIME = '30'

class SIYIMESSAGE:
    def __init__(self, debug=False):
        self._debug = debug
        logging.basicConfig(format='[%(levelname)s] %(asctime)s [SIYIMessage::%(funcName)s] : %(message)s',
                            level=logging.DEBUG if debug else logging.INFO)
        self._logger = logging.getLogger(self.__class__.__name__)
        self.HEADER = '5566'
        self._ctr = '01'
        self._seq = 0

    def incrementSEQ(self, val):
        val = max(0, min(65535, val + 1))
        self._seq = val
        seq_hex = f"{val:04x}"
        return seq_hex[2:] + seq_hex[:2]  # low + high

    def computeDataLen(self, data):
        if not isinstance(data, str): return "0000"
        if len(data) % 2 != 0: data = '0' + data
        L = len(data) // 2
        len_hex = f"{L:04x}"
        return len_hex[2:] + len_hex[:2]

    def encodeMsg(self, data, cmd_id):
        seq = self.incrementSEQ(self._seq)
        data_len = self.computeDataLen(data)
        msg_front = self.HEADER + self._ctr + data_len + '0000' + cmd_id + data
        crc = crc16_str_swap(msg_front)
        return msg_front + crc if crc else ''

    def decodeMsg(self, msg):
        if not isinstance(msg, str) or len(msg) < 20: return None
        msg_crc = msg[-4:]
        payload = msg[:-4]
        if crc16_str_swap(payload) != msg_crc: return None
        seq = int('0x' + msg[12:14] + msg[10:12], 16)
        cmd_id = msg[14:16]
        data_len = int('0x' + msg[8:10] + msg[6:8], 16)
        data = msg[16:16 + data_len * 2] if data_len > 0 else ''
        return data, data_len, cmd_id, seq

    def formatSdCardMsg(self):
        return self.encodeMsg("", COMMAND.FORMAT_SD_CARD)

    def setUtcTimeMsg(self, timestamp_us: int) -> str:
        data = toHex(timestamp_us, 64)
        return self.encodeMsg(data, COMMAND.SET_UTC_TIME)

# --- SIYISDK ---
class UtcTimeAckMsg:
    seq = 0
    ack = -1

class SIYISDK:
    def __init__(self, server_ip="192.168.144.25", port=37260, debug=True):
        self._debug = debug
        logging.basicConfig(format='[%(levelname)s] %(asctime)s [SIYISDK::%(funcName)s] : %(message)s',
                            level=logging.DEBUG if debug else logging.INFO)
        self._logger = logging.getLogger(self.__class__.__name__)
        self._server_ip = server_ip
        self._port = port
        self._BUFF_SIZE = 1024
        self._socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self._socket.settimeout(5)
        self._out_msg = SIYIMESSAGE(debug=debug)
        self._in_msg = SIYIMESSAGE(debug=debug)
        self._stop = False
        self._utc_time_ack = UtcTimeAckMsg()
        self._connected = False
        self._recv_thread = threading.Thread(target=self.recvLoop)

    def connect(self):
        try:
            self._recv_thread = threading.Thread(target=self.recvLoop)
            self._recv_thread.start()
            self._connected = True
            return True
        except Exception as e:
            self._logger.error(f"Failed to connect: {e}")
            return False

    def disconnect(self):
        self._stop = True
        try:
            self._socket.close()
        except: pass
        if self._recv_thread.is_alive():
            self._recv_thread.join()
        self._connected = False

    def sendMsg(self, msg):
        try:
            self._socket.sendto(bytes.fromhex(msg), (self._server_ip, self._port))
            return True
        except Exception as e:
            self._logger.error(f"Send failed: {e}")
            return False

    def recvLoop(self):
        while not self._stop:
            try:
                buff, _ = self._socket.recvfrom(self._BUFF_SIZE)
                self.bufferCallback(buff)
            except: continue

    def bufferCallback(self, buff):
        buff_str = buff.hex()
        HEADER = '5566'
        MIN_LEN = 20
        while len(buff_str) >= MIN_LEN:
            if buff_str[:4] != HEADER:
                buff_str = buff_str[1:]
                continue
            data_len = int('0x' + buff_str[8:10] + buff_str[6:8], 16)
            total_len = MIN_LEN + data_len * 2
            if len(buff_str) < total_len:
                break
            packet = buff_str[:total_len]
            buff_str = buff_str[total_len:]
            val = self._in_msg.decodeMsg(packet)
            if val:
                data, _, cmd_id, seq = val
                if cmd_id == COMMAND.SET_UTC_TIME:
                    self.parseSetUtcTimeAck(data, seq)

    def parseSetUtcTimeAck(self, msg, seq):
        try:
            self._utc_time_ack.seq = seq
            self._utc_time_ack.ack = int('0x' + msg, 16)
            self._logger.debug(f"Set UTC Time ACK = {self._utc_time_ack.ack}")
            return True
        except Exception as e:
            self._logger.error(f"Error parsing UTC ACK: {e}")
            return False

    def requestFormatSdCard(self):
        msg = self._out_msg.formatSdCardMsg()
        return self.sendMsg(msg)

    def requestSetUTCTime(self, timestamp_us):
        msg = self._out_msg.setUtcTimeMsg(timestamp_us)
        return self.sendMsg(msg)

def format_sd_card(cam):
    cam.requestFormatSdCard()
    print("Format SD card terkirim.")

def set_jakarta_time(cam):
    t0 = time()
    offset = ZoneInfo("Asia/Jakarta").utcoffset(datetime.now()).total_seconds()
    ts_us = int((t0 + offset) * 1_000_000)
    ok = cam.requestSetUTCTime(ts_us)
    jkt_str = datetime.now(ZoneInfo("Asia/Jakarta")).strftime("%Y-%m-%d %H:%M:%S")
    print(f"Set kamera ke {jkt_str} WIB → terkirim: {ok}")

def main():
    parser = argparse.ArgumentParser(description="Kontrol kamera SIYI: format SD card dan set waktu")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("-f", "--format", action="store_true", help="Format SD card")
    group.add_argument("-t", "--time", action="store_true", help="Set waktu ke Asia/Jakarta")
    args = parser.parse_args()

    cam = SIYISDK(server_ip="192.168.144.25", port=37260)
    if not cam.connect():
        print(" Gagal koneksi ke kamera.")
        sys.exit(1)

    if args.format:
        format_sd_card(cam)
    elif args.time:
        set_jakarta_time(cam)

    cam.disconnect()

if __name__ == "__main__":
    main()
