import serial
import struct
import time

# 아두이노 연결
ser = serial.Serial(
    port='COM8',  # Change to your serial port
    baudrate=115200,
    timeout=1,    # Read timeout in seconds
    write_timeout=1 # Write timeout in seconds
)

# Packet 포맷: < = little endian
# B = uint8_t, I = uint32_t, B = uint8_t, 21H = 21 * uint16_t
packet_format = "<BIB21H"
packet_size = struct.calcsize(packet_format)


try:
    # Ensure the port is open
    if not ser.is_open:
        ser.open()

    print(f"Serial port {ser.port} opened successfully.")

    # Data to send (must be bytes)
    # message = "\x41"
    # encoded_message = message.encode('utf-8') # Encode string to bytes

    # # Write the data
    # bytes_written = ser.write(encoded_message)
    # print(f"Sent {bytes_written} bytes: ")
    # time.sleep(10)

    while True:
        while ser.in_waiting == 0:
            pass
        # header = ser.read(1)
        # while header != 0xA5:
        #     header = ser.read(1)
        #     print(header)
        header_idx = 0
        data_read = ser.read(packet_size * 3)
        if data_read:
            # print(data_read)
            for header_idx in range(packet_size * 2):
                if hex(data_read[header_idx]) == hex(0xa5):
                    # print(hex(data_read[header_idx]))
                    break
            data = data_read[header_idx: packet_size + header_idx]
            try:
                print(data)
            except:
                continue
            if len(data) == packet_size:
                stx, t_us, count, *vals = struct.unpack(packet_format, data)
                print(f"STX={hex(stx)}, t_us={t_us}, count={count}, vals={vals}")

except serial.SerialException as e:
    print(f"Serial port error: {e}")
except Exception as e:
    print(f"An unexpected error occurred: {e}")
finally:
    # Close the serial port
    if ser.is_open:
        ser.close()
        print(f"Serial port {ser.port} closed.")



# while True:
#     ser.write(0x41)
#     print(ser.read(2))
    # # ser.
    # data = ser.read(packet_size)  # 정확히 패킷 크기만큼 읽기
    # if data:
    #     print(data)
    #     if len(data) == packet_size:
    #         stx, t_us, count, *vals = struct.unpack(packet_format, data)
    #         print(f"STX={hex(stx)}, t_us={t_us}, count={count}, vals={vals}")
