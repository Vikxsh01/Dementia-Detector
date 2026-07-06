import struct, zlib

def make_chunk(chunk_type, data):
    c = struct.pack('>I', len(data)) + chunk_type + data
    return c + struct.pack('>I', zlib.crc32(c[4:]) & 0xffffffff)

sig  = b'\x89PNG\r\n\x1a\n'
ihdr = make_chunk(b'IHDR', struct.pack('>IIBBBBB', 4, 4, 8, 2, 0, 0, 0))
raw  = b''.join(b'\x00\xff\xff\xff\xff' for _ in range(4))
idat = make_chunk(b'IDAT', zlib.compress(raw))
iend = make_chunk(b'IEND', b'')

with open('test.png', 'wb') as f:
    f.write(sig + ihdr + idat + iend)

print('test.png created successfully')
