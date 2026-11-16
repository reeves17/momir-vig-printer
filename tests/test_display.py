from momir.display import SEGMENTS, TM1637, encode, mv_text


class Pin:
    """Fake GPIO output that logs (name, level) transitions into a shared trace."""

    def __init__(self, name, trace):
        self.name, self.trace, self.level = name, trace, None

    def on(self):
        self.level = 1
        self.trace.append((self.name, 1))

    def off(self):
        self.level = 0
        self.trace.append((self.name, 0))


def decode_bytes(trace):
    """Recover the bytes clocked out: DIO is sampled on each CLK rising edge, 9 clocks per byte."""
    clk = dio = 1
    bits, out = [], []
    started = False
    for name, level in trace:
        if name == "dio":
            if clk == 1 and dio == 1 and level == 0:      # start condition
                started, bits = True, []
            dio = level
        else:
            if level == 1 and clk == 0 and started:
                bits.append(dio)
                if len(bits) == 9:                         # 8 data bits + ACK clock
                    out.append(sum(b << i for i, b in enumerate(bits[:8])))
                    assert bits[8] == 0, "DIO must be low during the ACK clock"
                    bits = []
            clk = level
    return out


def test_encode_right_aligns_and_handles_points():
    assert encode("12") == [0, 0, 0, 0, SEGMENTS["1"], SEGMENTS["2"]]
    assert encode("1.5")[-2] == SEGMENTS["1"] | 0x80
    assert len(encode("TOO LONG TEXT")) == 6


def test_mv_text_formats():
    assert mv_text(3, 4533) == " 3.4533"
    assert len(encode(mv_text(3, 4533))) == 6                 # the point shares the 3's digit
    assert encode(mv_text(3, 4533))[1] == SEGMENTS["3"] | 0x80
    assert mv_text(16, 1) == "16.   1"
    assert mv_text(14, 0) == "14.  --"


def test_tm1637_protocol_and_digit_order():
    trace = []
    d = TM1637(Pin("clk", trace), Pin("dio", trace), brightness=3,
               digit_order=[2, 1, 0, 5, 4, 3], delay=lambda: None)
    trace.clear()
    d.show("123456")
    sent = decode_bytes(trace)
    digits = [SEGMENTS[c] for c in "123456"]
    frame = [0] * 6
    for i, pos in enumerate([2, 1, 0, 5, 4, 3]):
        frame[pos] = digits[i]
    assert sent == [0x40, 0xC0, *frame, 0x88 | 3]
