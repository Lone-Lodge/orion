"""What lldb shows of a program built with `orbit debug`, in Orion's own words.

`orbit debug` loads it by itself, and so does the VS Code extension. By hand: `command script import orion_lldb.py`.
A record is `Wolf{name: "grey", hp: 5}` and a list `[1.5, 2.5]`, read out of the memory of the program
as runtime/orion_heap.c lays it, so nothing of the program has to run for it. `orion where` tells of the
whole way to where it stands, with all names and what they are.
"""
import json
import os
import re
import struct
import sys

try:
    import lldb
except ImportError:  # only the words are wanted
    lldb = None

MOST, DEEP = 12, 4
SCALARS = {0: ("<B", 1), 1: ("<f", 4), 2: ("<b", 1), 3: ("<B", 1), 4: ("<h", 2), 5: ("<H", 2), 6: ("<i", 4), 7: ("<I", 4), 8: ("<q", 8)}


class Memory:
    """The program's memory, a word at a time."""

    def __init__(self, target):
        self.process = target.GetProcess()
        self.target = target

    def read(self, at, count):
        error = lldb.SBError()
        got = self.process.ReadMemory(at, count, error) if count else b""
        if error.Fail() or got is None or len(got) != count:
            raise ValueError("not there")
        return bytes(got)

    def word(self, at):
        return struct.unpack("<q", self.read(at, 8))[0]

    def shape(self, number):
        """How a record lies in a packed list: its size, and the shape and place of each field."""
        found = self.target.FindFirstGlobalVariable("orion_shape_rows")
        rows = found.GetLoadAddress() if found.IsValid() else lldb.LLDB_INVALID_ADDRESS
        if rows == lldb.LLDB_INVALID_ADDRESS:
            symbols = self.target.FindSymbols("orion_shape_rows")
            rows = symbols[0].GetSymbol().GetStartAddress().GetLoadAddress(self.target)
        row = self.word(rows + 8 * (number - 16))
        size, count = self.word(row), self.word(row + 8)
        return size, [(self.word(row + 16 + 16 * k), self.word(row + 24 + 16 * k)) for k in range(count)]


def number_words(x):
    if x != x or x in (float("inf"), float("-inf")):
        return str(x)
    said = "%.6g" % x
    return said if any(c in said for c in ".en") else said + ".0"


def text_words(memory, at):
    if at == 0:
        return "(nothing yet)"
    count = memory.word(at - 8)
    if count < 0 or count > 1 << 40:
        raise ValueError("no text")
    said = memory.read(at, min(count, 200)).decode("utf-8", "replace")
    said = said.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
    return '"%s"%s' % (said, "" if count <= 200 else "... (%d bytes)" % count)


def packed_words(memory, kind, at, shape, deep):
    """One item of a list that takes only the bytes it needs."""
    if shape < 16:
        how, size = SCALARS[shape]
        got = struct.unpack(how, memory.read(at, size))[0]
        if shape == 0:
            return "true" if got else "false"
        if shape == 1:
            return number_words(got)
        return word_words(memory, kind, got & (1 << 64) - 1, deep)
    _, parts = memory.shape(shape)
    inside = kind.GetPointeeType() if kind.IsPointerType() else kind
    out = []
    for k, (part, place) in enumerate(parts):
        field = inside.GetFieldAtIndex(k)
        out.append("%s: %s" % (field.GetName(), packed_words(memory, field.GetType(), at + place, part, deep - 1)))
    return "%s{%s}" % (inside.GetName(), ", ".join(out))


def word_words(memory, kind, word, deep):
    """What the word `word` says, when it is a `kind`."""
    if kind.IsPointerType():
        if word == 0:
            return "(nothing yet)" if deep == DEEP else "(being changed)"
        return inside_words(memory, kind.GetPointeeType(), word, deep)
    signed = word - (1 << 64) if word >> 63 else word
    basic = kind.GetBasicType()
    if basic in (lldb.eBasicTypeDouble, lldb.eBasicTypeFloat) or kind.GetName() in ("real", "f32"):
        return number_words(struct.unpack("<d", struct.pack("<Q", word))[0])
    if kind.GetName() in ("truth", "bool"):
        return "true" if word else "false"
    ways = kind.GetEnumMembers()
    if ways.GetSize():
        return ways[word].GetName() if word < ways.GetSize() else str(signed)
    return str(signed)


def inside_words(memory, kind, at, deep):
    name = re.sub(r"^(list|table)<(.*)>$", r"\1 of \2", kind.GetName() or "")
    if name == "char":
        return text_words(memory, at)
    if name == "void":
        return "(a function or something unknown)"
    if deep <= 0:
        return "%s{...}" % name if not name.startswith("list of") else "[...]"
    if name.startswith("list of "):
        room, count = memory.word(at), memory.word(at + 8)
        if count < 0 or count > 1 << 40:
            raise ValueError("no list")
        item = kind.GetFieldAtIndex(2).GetType().GetArrayElementType()
        shape = -room >> 40 if room < 0 else 8
        size = SCALARS[shape][1] if shape < 16 else memory.shape(shape)[0]
        out = []
        for i in range(min(count, MOST)):
            here = at + 16 + i * size
            out.append(word_words(memory, item, memory.word(here) & (1 << 64) - 1, deep - 1) if shape == 8 else packed_words(memory, item, here, shape, deep - 1))
        return "[%s%s]" % (", ".join(out), ", ... %d in all" % count if count > MOST else "")
    if name.startswith("table of "):
        entries, count, by_number = memory.word(at), memory.word(at + 16), memory.word(at + 56)
        value = kind.GetFieldAtIndex(0).GetType().GetPointeeType().GetFieldAtIndex(1).GetType()
        out = []
        for i in range(min(count, MOST)):
            key = memory.word(entries + i * 16)
            held = memory.word(entries + i * 16 + 8) & (1 << 64) - 1
            out.append("%s: %s" % (key if by_number else text_words(memory, key), word_words(memory, value, held, deep - 1)))
        return "{%s%s}" % (", ".join(out), ", ... %d in all" % count if count > MOST else "")
    count = kind.GetNumberOfFields()
    first = kind.GetFieldAtIndex(0) if count else None
    if first is not None and first.GetName() == "is" and first.GetType().GetEnumMembers().GetSize():
        ways = first.GetType().GetEnumMembers()
        which = memory.word(at)
        if not 0 <= which < ways.GetSize():
            raise ValueError("no such choice")
        way = ways[which].GetName()
        said = {"Some": "some", "None": "none", "Ok": "ok", "Err": "error"}.get(way, way) if name.startswith(("maybe ", "result ")) else way
        held = []
        for k in range(1, count):
            field = kind.GetFieldAtIndex(k)
            if field.GetName().rsplit("_", 1)[0] == way:
                held.append(word_words(memory, field.GetType(), memory.word(at + field.GetOffsetInBytes()) & (1 << 64) - 1, deep - 1))
        return "%s(%s)" % (said, ", ".join(held)) if held else said
    out = []
    for k in range(count):
        field = kind.GetFieldAtIndex(k)
        out.append("%s: %s" % (field.GetName(), word_words(memory, field.GetType(), memory.word(at + 8 * k) & (1 << 64) - 1, deep - 1)))
    if name.startswith("("):
        return "(%s)" % ", ".join(one.split(": ", 1)[1] for one in out)
    return "%s{%s}" % (name, ", ".join(out))


def words(value, deep=DEEP):
    """What a name in the program stands for, as Orion writes it."""
    kind = value.GetType()
    try:
        if kind.GetName() == "f32" and kind.GetByteSize() == 4:
            return number_words(struct.unpack("<f", struct.pack("<I", value.GetValueAsUnsigned()))[0])
        raw = value.GetData().GetUnsignedInt64(lldb.SBError(), 0)
        return word_words(Memory(value.GetTarget()), kind, raw, deep)
    except (ValueError, IndexError, struct.error):
        return "(nothing yet)"


def is_ours(frame):
    """Is the frame a function of the program, and not of what runs it?"""
    return (frame.GetLineEntry().GetFileSpec().GetFilename() or "").endswith(".or")


def frames_of(thread, most=400):
    """The frames, the innermost first. One that calls itself for ever has a million, and nobody asks for those."""
    for i in range(most):
        frame = thread.GetFrameAtIndex(i)
        if not frame.IsValid():
            return
        yield frame


def summary(value, _inside):
    if value.GetTypeName() == "char *":
        return words(value)
    kind = value.GetType().GetPointeeType()
    return words(value) if kind.GetNumberOfFields() and is_ours(value.GetFrame()) else None


def place(frame):
    line = frame.GetLineEntry()
    return "%s:%d" % (line.GetFileSpec().fullpath, line.GetLine())


def tell(thread, out, frames=12, only=()):
    """The way to where a thread stands, the innermost first, with the names in each function."""
    shown, last, again = 0, None, 0
    for frame in frames_of(thread):
        if not is_ours(frame):
            continue
        # The same place in the same function many times over is said once.
        if last == frame.GetPC():
            again += 1
            continue
        if again:
            out.write("  ... %s%d times in itself\n" % ("more than " if again > 390 else "", again + 1))
        last, again = frame.GetPC(), 0
        shown += 1
        if shown > frames:
            out.write("  ... and further out\n")
            break
        out.write("  %s  %s\n" % (frame.GetFunctionName().split("(")[0].lstrip(":"), place(frame)))
        seen = set()
        for value in frame.GetVariables(True, True, False, True):
            name = value.GetName()
            if name in seen or (only and name not in only):
                continue
            seen.add(name)
            out.write("      %s = %s\n" % (name, "(not kept: only `--deep` keeps it here)" if value.GetError().Fail() else words(value)))
    if again:
        out.write("  ... %s%d times in itself\n" % ("more than " if again > 390 else "", again + 1))


def where_command(debugger, _command, context, result, _inside):
    class Out:
        def write(self, said):
            result.PutCString(said.rstrip("\n"))

    tell(context.GetThread(), Out())


def __lldb_init_module(debugger, _inside):
    for said in (
        "type summary add -w orion -F orion_lldb.summary -x \"^.+ \\*$\"",
        "type category enable orion",
        "command script add -o -f orion_lldb.where_command orion",
        # The runtime and the C library are stepped over, not into.
        "settings set target.process.thread.step-avoid-regexp ^(orion_|__orion|std::)",
    ):
        debugger.HandleCommand(said)


# ---- `orbit debug` without anybody at the keys ----

class Missing(Exception):
    pass


def steps_of(path):
    """`w.at[0].x` as its steps: a name, then fields as text and places as numbers."""
    found = re.findall(r"[A-Za-z_][A-Za-z_0-9]*|\[[^\]]*\]", path)
    if not found or found[0].startswith("["):
        raise Missing(path)
    return [one[1:-1].strip('"') if one.startswith("[") and '"' in one else int(one[1:-1]) if one.startswith("[") else one for one in found]


def follow(frame, path):
    """What `w.at[0]` stands for in a frame, in words."""
    steps = steps_of(path)
    value = next((v for v in frame.GetVariables(True, True, False, True) if v.GetName() == steps[0]), None)
    if value is None:
        raise Missing(steps[0])
    if len(steps) == 1:
        return words(value)
    memory = Memory(value.GetTarget())
    kind, word = value.GetType(), value.GetData().GetUnsignedInt64(lldb.SBError(), 0)
    for i, step in enumerate(steps[1:], 1):
        if not kind.IsPointerType() or word == 0:
            raise Missing(path)
        inside = kind.GetPointeeType()
        if isinstance(step, int):
            count, room = memory.word(word + 8), memory.word(word)
            if not inside.GetName().startswith(("list of ", "list<")) or not 0 <= step < count:
                raise Missing(path)
            kind = inside.GetFieldAtIndex(2).GetType().GetArrayElementType()
            shape = -room >> 40 if room < 0 else 8
            if shape != 8:
                size = SCALARS[shape][1] if shape < 16 else memory.shape(shape)[0]
                here = word + 16 + step * size
                for field in steps[i + 1:]:
                    inside = kind.GetPointeeType()
                    names = [inside.GetFieldAtIndex(k).GetName() for k in range(inside.GetNumberOfFields())]
                    if field not in names:
                        raise Missing(path)
                    k = names.index(field)
                    part, place_in = memory.shape(shape)[1][k]
                    kind, here, shape = inside.GetFieldAtIndex(k).GetType(), here + place_in, part
                return packed_words(memory, kind, here, shape, DEEP)
            word = memory.word(word + 16 + step * 8) & (1 << 64) - 1
        else:
            names = [inside.GetFieldAtIndex(k).GetName() for k in range(inside.GetNumberOfFields())]
            if step not in names:
                raise Missing(path)
            k = names.index(step)
            kind, word = inside.GetFieldAtIndex(k).GetType(), memory.word(word + 8 * k) & (1 << 64) - 1
    return word_words(memory, kind, word, DEEP)


def holds(frame, asked):
    """Does `w.hp < 0` hold in a frame? Something that is not there yet makes it false."""
    for either in re.split(r"\s+or\s+", asked):
        if all(one_holds(frame, one) for one in re.split(r"\s+and\s+", either)):
            return True
    return False


def one_holds(frame, asked):
    cut = re.match(r"(.+?)\s*(is not|is|<=|>=|<|>)\s*(.+)$", asked.strip())
    if not cut:
        return side(frame, asked) == "true"
    left, how, right = side(frame, cut.group(1)), cut.group(2), side(frame, cut.group(3))
    if left is None or right is None:
        return False
    try:
        left, right = float(left), float(right)
    except ValueError:
        if how[0] != "i":
            return False
    if how == "is":
        return left == right
    if how == "is not":
        return left != right
    return {"<": left < right, ">": left > right, "<=": left <= right, ">=": left >= right}[how]


def side(frame, said):
    said = said.strip()
    if said in ("true", "false") or said.startswith('"') or re.match(r"-?[0-9]", said):
        return said
    try:
        return follow(frame, said)
    except (Missing, ValueError, struct.error):
        return said if re.match(r"[a-z_]+$", said) else None


def drive(debugger):
    """Runs the program that ORION_DEBUG tells of, and says what stood where it stopped."""
    asked = json.loads(os.environ["ORION_DEBUG"])
    # A file of our own, written line by line: `sys.stdout` belongs to lldb here, and what waited in it was lost at times.
    out = open(os.dup(1), "w", buffering=1, encoding="utf-8", errors="replace")
    debugger.SetAsync(False)
    # What lldb itself says of a program that begins and ends is not asked for.
    debugger.SetOutputFile(lldb.SBFile.Create(open(os.devnull, "w")))
    debugger.SetErrorFile(lldb.SBFile.Create(open(os.devnull, "w")))
    target = debugger.CreateTarget(asked["exe"])
    ours = {}
    for said in asked["at"]:
        name, _, line = said.rpartition(":")
        made = target.BreakpointCreateByLocation(name, int(line)) if line.isdigit() and name else target.BreakpointCreateByName(said)
        if made.GetNumLocations() == 0:
            out.write("orbit: nothing runs at `%s`: name a line that does something, `file.or:12`, or a function\n" % said)
            return finish(asked, 1)
        ours[made.GetID()] = said
    trap = target.BreakpointCreateByName("orion_trail_note_trap").GetID()
    pause = target.BreakpointCreateByName("orion_breakpoint").GetID()
    info = lldb.SBLaunchInfo(asked["args"])
    info.SetWorkingDirectory(os.getcwd())
    if os.name != "nt":
        for number in (0, 1, 2):
            info.AddDuplicateFileAction(number, number)
    error = lldb.SBError()
    process = target.Launch(info, error)
    if error.Fail():
        out.write("orbit: %s\n" % error)
        return finish(asked, 1)
    left, fallen = asked["times"], False
    while process.GetState() == lldb.eStateStopped:
        thread = next((t for t in process if t.GetStopReason() not in (lldb.eStopReasonNone, lldb.eStopReasonInvalid)), process.GetSelectedThread())
        which = thread.GetStopReasonDataAtIndex(0) if thread.GetStopReason() == lldb.eStopReasonBreakpoint else 0
        frame = next((f for f in frames_of(thread) if is_ours(f)), thread.GetFrameAtIndex(0))
        if which == pause and ours:  # it is not what was asked for
            thread.ReturnFromFrame(thread.GetFrameAtIndex(0), lldb.SBValue())
            process.Continue()
            continue
        if which in ours or which == pause:
            if which in ours and asked["if"] and not holds(frame, asked["if"]):
                process.Continue()
                continue
            out.write("\nat %s\n" % (ours.get(which) or "breakpoint()"))
            if asked["show"]:
                for one in asked["show"]:
                    try:
                        out.write("  %s = %s\n" % (one, follow(frame, one)))
                    except (Missing, ValueError, struct.error):
                        out.write("  %s: nothing here is called that\n" % one)
            else:
                tell(thread, out)
            if which == pause:  # we have stopped for it already
                thread.ReturnFromFrame(thread.GetFrameAtIndex(0), lldb.SBValue())
            left -= 1
            if left <= 0:
                finish(asked, 0)
                return process.Kill()
        elif which == trap:
            if not fallen:
                out.write("\nit stopped here\n")
                tell(thread, out)
            target.BreakpointDelete(trap)
        elif thread.GetStopReason() in (lldb.eStopReasonSignal, lldb.eStopReasonException):
            out.write("\nit stopped here: %s\n" % thread.GetStopDescription(200))
            tell(thread, out)
            # The program may have words of its own for it, and then it ends by itself.
            if fallen:
                finish(asked, 70)
                return process.Kill()
            fallen = True
        out.flush()
        process.Continue()
    finish(asked, process.GetExitStatus())


def finish(asked, code):
    sys.stdout.flush()
    with open(asked["code"], "w") as f:
        f.write(str(code))
    # lldb has a word to say of a program that was ended, after everything else.
    for number in (1, 2):
        os.dup2(os.open(os.devnull, os.O_WRONLY), number)
