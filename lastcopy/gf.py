"""Arithmetic on bytes. Every answer is again a byte."""
EXP, LOG = [0] * 255, [0] * 256
_v = 1
for _i in range(255):
    EXP[_i], LOG[_v] = _v, _i
    _v <<= 1
    if _v > 255:
        _v ^= 0x11D


def mul(a, b):
    return 0 if a == 0 or b == 0 else EXP[(LOG[a] + LOG[b]) % 255]


def div(a, b):
    if b == 0:
        raise ZeroDivisionError("there is no dividing by zero here either")
    return 0 if a == 0 else EXP[(LOG[a] - LOG[b]) % 255]
