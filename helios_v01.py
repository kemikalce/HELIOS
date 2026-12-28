import struct
import zlib
import random

MAGIC = b"HELIOS01"

# Message types
INTRODUCTION = 1
CHALLENGE = 2
RESPONSE = 3


def make_packet(message_type, sequence, payload):
    header = struct.pack(
        ">8sBHI",
        MAGIC,
        message_type,
        sequence,
        len(payload)
    )

    body = header + payload
    checksum = struct.pack(">I", zlib.crc32(body))

    return body + checksum


def encode_bits(data):
    bits = []
    for byte in data:
        for shift in range(7, -1, -1):
            bits.append((byte >> shift) & 1)
    return bits


def repeat_encode(bits):
    return [bit for bit in bits for _ in range(3)]


def simulate_channel(bits, error_rate=0.01):
    damaged = bits.copy()

    for i in range(len(damaged)):
        if random.random() < error_rate:
            damaged[i] ^= 1

    return damaged


def majority_decode(bits):
    if len(bits) % 3:
        raise ValueError("Invalid repetition length")

    decoded = []

    for i in range(0, len(bits), 3):
        group = bits[i:i + 3]
        decoded.append(1 if sum(group) >= 2 else 0)

    return decoded


def bits_to_bytes(bits):
    if len(bits) % 8:
        raise ValueError("Invalid byte alignment")

    output = bytearray()

    for i in range(0, len(bits), 8):
        value = 0
        for bit in bits[i:i + 8]:
            value = (value << 1) | bit
        output.append(value)

    return bytes(output)


def decode_packet(data):
    header_size = struct.calcsize(">8sBHI")

    if len(data) < header_size + 4:
        raise ValueError("Packet too short")

    header = data[:header_size]
    magic, message_type, sequence, length = struct.unpack(
        ">8sBHI", header
    )

    if magic != MAGIC:
        raise ValueError("Unknown protocol")

    expected_size = header_size + length + 4

    if len(data) != expected_size:
        raise ValueError("Incorrect packet length")

    body = data[:-4]
    received_crc = struct.unpack(">I", data[-4:])[0]
    calculated_crc = zlib.crc32(body)

    if received_crc != calculated_crc:
        raise ValueError("CRC verification failed")

    payload = data[header_size:-4]

    return message_type, sequence, payload


def transmit(packet):
    bits = encode_bits(packet)
    protected = repeat_encode(bits)

    received = simulate_channel(
        protected,
        error_rate=0.01
    )

    recovered = majority_decode(received)
    return bits_to_bytes(recovered)


def main():
    random.seed(42)

    print("=" * 55)
    print("PROJECT HELIOS - PROTOTYPE v0.1")
    print("MATHEMATICAL FIRST-CONTACT SIMULATION")
    print("=" * 55)

    introduction = (
        "1+1=2;2+1=3;2*3=6;3*3=9;"
        "PRIMES=2,3,5,7,11,13,17,19"
    ).encode()

    print("\n[1] Constructing mathematical introduction")

    packet = make_packet(
        INTRODUCTION,
        1,
        introduction
    )

    print("[2] Encoding binary packet")
    print("[3] Applying triple repetition")
    print("[4] Simulating noisy communication channel")

    try:
        received = transmit(packet)
        msg_type, sequence, payload = decode_packet(received)

        print("[5] Packet integrity: PASS")
        print("[6] Message type:", msg_type)
        print("[7] Sequence:", sequence)
        print("[8] Recovered message:", payload.decode())

    except ValueError as error:
        print("[FAIL]", error)
        return

    print("\n" + "-" * 55)
    print("TWO-WAY MATHEMATICAL EXCHANGE")
    print("-" * 55)

    # Sender gives the receiver a mathematical challenge.
    n = 31
    challenge = f"f(n)=n^2+n+1;n={n}".encode()

    challenge_packet = make_packet(
        CHALLENGE,
        2,
        challenge
    )

    decoded = decode_packet(transmit(challenge_packet))

    print("Sender challenge:", decoded[2].decode())

    # Simulated independent receiver calculates the answer.
    answer = n**2 + n + 1

    response = f"n={n};answer={answer}".encode()

    response_packet = make_packet(
        RESPONSE,
        3,
        response
    )

    returned = decode_packet(transmit(response_packet))

    print("Receiver response:", returned[2].decode())

    expected = 993
    success = returned[2] == b"n=31;answer=993"

    print("\nEXCHANGE VERIFICATION:",
          "PASS" if success and answer == expected else "FAIL")

    print("\nSimulation complete.")
    print("No external transmission was performed.")


if __name__ == "__main__":
    main()
