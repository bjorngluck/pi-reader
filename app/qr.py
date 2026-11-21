# Byte-mode QR, error level L, mask 0. Enough for a WIFI: string.
# No extra libraries. 1 means a black module.

_EXP = [0] * 512
_LOG = [0] * 256
_x = 1
for _i in range(255):
    _EXP[_i] = _x
    _LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    _EXP[_i] = _EXP[_i - 255]


def _mul(a, b):
    if a == 0 or b == 0:
        return 0
    return _EXP[_LOG[a] + _LOG[b]]


# version: (data codewords, ecc per block, blocks)
_LEVEL_L = {
    1: (19, 7, 1),
    2: (34, 10, 1),
    3: (55, 15, 1),
    4: (80, 20, 1),
    5: (108, 26, 1),
    6: (136, 18, 2),
}

_BYTE_CAP = {1: 17, 2: 32, 3: 53, 4: 78, 5: 106, 6: 134}

_ALIGN = {
    1: [],
    2: [6, 18],
    3: [6, 22],
    4: [6, 26],
    5: [6, 30],
    6: [6, 34],
}


def _rs(data, ecc_len):
    gen = [1]
    for i in range(ecc_len):
        nxt = [0] * (len(gen) + 1)
        for j, coef in enumerate(gen):
            nxt[j] ^= coef
            nxt[j + 1] ^= _mul(coef, _EXP[i])
        gen = nxt
    res = list(data) + [0] * ecc_len
    for i in range(len(data)):
        coef = res[i]
        if coef == 0:
            continue
        for j, gen_coef in enumerate(gen):
            res[i + j] ^= _mul(gen_coef, coef)
    return res[-ecc_len:]


def _version_for(length):
    for version in range(1, 7):
        if length <= _BYTE_CAP[version]:
            return version
    raise ValueError("qr too long")


def data_codewords(payload):
    """Data codewords before error correction. payload is bytes."""
    if isinstance(payload, str):
        payload = payload.encode("utf-8")
    version = _version_for(len(payload))
    data_cw, _ecc, _blocks = _LEVEL_L[version]
    bits = []

    def add(value, width):
        for shift in range(width - 1, -1, -1):
            bits.append((value >> shift) & 1)

    add(0x4, 4)
    add(len(payload), 8)
    for byte in payload:
        add(byte, 8)
    capacity = data_cw * 8
    spare = capacity - len(bits)
    add(0, min(4, spare))
    while len(bits) % 8 != 0:
        bits.append(0)
    out = []
    for i in range(0, len(bits), 8):
        value = 0
        for bit in bits[i:i + 8]:
            value = (value << 1) | bit
        out.append(value)
    pad = (0xEC, 0x11)
    n = 0
    while len(out) < data_cw:
        out.append(pad[n % 2])
        n += 1
    return version, out


def _interleave(data, version):
    data_cw, ecc_len, blocks = _LEVEL_L[version]
    size = data_cw // blocks
    parts = []
    eccs = []
    for index in range(blocks):
        block = data[index * size:(index + 1) * size]
        parts.append(block)
        eccs.append(_rs(block, ecc_len))
    out = []
    for col in range(size):
        for block in parts:
            out.append(block[col])
    for col in range(ecc_len):
        for block in eccs:
            out.append(block[col])
    return out


def _bits(codewords):
    out = []
    for word in codewords:
        for shift in range(7, -1, -1):
            out.append((word >> shift) & 1)
    return out


def _reserve(reserved, matrix, x, y, black):
    reserved[y][x] = True
    matrix[y][x] = 1 if black else 0


def _finder(matrix, reserved, x0, y0):
    size = len(matrix)
    for dy in range(-1, 8):
        for dx in range(-1, 8):
            x = x0 + dx
            y = y0 + dy
            if x < 0 or y < 0 or x >= size or y >= size:
                continue
            if 0 <= dx <= 6 and 0 <= dy <= 6:
                black = dx in (0, 6) or dy in (0, 6) or (2 <= dx <= 4 and 2 <= dy <= 4)
            else:
                black = False
            _reserve(reserved, matrix, x, y, black)


def _align(matrix, reserved, cx, cy):
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            dist = abs(dx)
            if abs(dy) > dist:
                dist = abs(dy)
            _reserve(reserved, matrix, cx + dx, cy + dy, dist != 1)


def _format_bits(mask):
    # ECC level L is 01. Ten BCH shifts, then the fixed format mask.
    data = (1 << 3) | mask
    rem = data
    for _ in range(10):
        rem = (rem << 1) ^ (((rem >> 9) & 1) * 0x537)
    return ((data << 10) | (rem & 0x3FF)) ^ 0x5412


def matrix(payload):
    """Return a list of rows. Each cell is 1 (black) or 0 (white)."""
    version, data = data_codewords(payload)
    words = _interleave(data, version)
    size = 21 + 4 * (version - 1)
    grid = [[0] * size for _ in range(size)]
    reserved = [[False] * size for _ in range(size)]
    _finder(grid, reserved, 0, 0)
    _finder(grid, reserved, size - 7, 0)
    _finder(grid, reserved, 0, size - 7)
    for i in range(size):
        black = (i % 2) == 0
        if not reserved[6][i]:
            _reserve(reserved, grid, i, 6, black)
        if not reserved[i][6]:
            _reserve(reserved, grid, 6, i, black)
    for cy in _ALIGN[version]:
        for cx in _ALIGN[version]:
            if reserved[cy][cx]:
                continue
            _align(grid, reserved, cx, cy)
    _reserve(reserved, grid, 8, 4 * version + 9, True)
    for i in range(9):
        reserved[8][i] = True
        reserved[i][8] = True
    for i in range(8):
        reserved[8][size - 1 - i] = True
        reserved[size - 1 - i][8] = True
    bits = _bits(words)
    index = 0
    right = size - 1
    while right > 0:
        if right == 6:
            right -= 1
        upward = ((right + 1) & 2) == 0
        for vert in range(size):
            y = (size - 1 - vert) if upward else vert
            for shift in range(2):
                x = right - shift
                if reserved[y][x]:
                    continue
                bit = bits[index] if index < len(bits) else 0
                index += 1
                if ((x + y) & 1) == 0:
                    bit ^= 1
                grid[y][x] = bit
        right -= 2
    bits15 = _format_bits(0)
    for i in range(15):
        bit = (bits15 >> i) & 1
        if i < 6:
            grid[i][8] = bit
        elif i < 8:
            grid[i + 1][8] = bit
        else:
            grid[size - 15 + i][8] = bit
        if i < 8:
            grid[8][size - 1 - i] = bit
        elif i < 9:
            grid[8][15 - i] = bit
        else:
            grid[8][15 - i - 1] = bit
    return grid


def draw(buf, grid, x0, y0, scale, set_pixel):
    for y, row in enumerate(grid):
        for x, black in enumerate(row):
            if not black:
                continue
            for dy in range(scale):
                for dx in range(scale):
                    set_pixel(buf, x0 + x * scale + dx, y0 + y * scale + dy)
