#!/usr/bin/env python3
"""vendor/vulkan_min.h: the part of Khronos' Vulkan headers that runtime/gpu_vulkan.c and gpu_upscale.h use.

The whole of them is a megabyte, and nobody should have to install them to build a
game. Run this when gpu_vulkan.c begins to use something new:

    python3 tools/vulkan_header.py /usr/include/vulkan
"""
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
headers = Path(sys.argv[1])
used = "".join((root / "runtime" / name).read_text() for name in ("gpu_vulkan.c", "gpu_upscale.h"))

platform = (headers / "vk_platform.h").read_text()
core = "\n".join((headers / name).read_text() for name in ("vulkan_core.h", "vulkan_win32.h", "vulkan_xlib.h", "vulkan_android.h"))
core = re.sub(r"/\*.*?\*/|//[^\n]*", "", core, flags=re.S)

# Every declaration by the names it declares.
kept, by_name, members = [], {}, {}
pattern = re.compile(
    r"^#define[ \t]+\w+(?:[^\n]*\\\n)*[^\n]*"
    r"|^VK_DEFINE_(?:NON_DISPATCHABLE_)?HANDLE\((\w+)\)"
    r"|^typedef (?:struct|union|enum) (\w+) \{.*?\} \w+;"
    r"|^typedef [^;{]*;"
    r"|^static const \w+ \w+ = [^;]*;", re.S | re.M)
for match in pattern.finditer(core):
    body = match.group(0)
    if body.startswith("#define"):
        name = re.match(r"#define[ \t]+(\w+)", body).group(1)
        # Written out below, as they are on 64 bits.
        if name.startswith("VK_DEFINE_") or name.startswith("VK_USE_64") or name == "VK_NULL_HANDLE":
            continue
    elif body.startswith("VK_DEFINE"):
        name = match.group(1)
    elif match.group(2):
        name = match.group(2)
        if body.startswith("typedef enum"):
            for word in re.findall(r"^\s*(\w+)\s*=", body, re.M):
                by_name.setdefault(word, len(kept))
                members.setdefault(len(kept), set()).add(word)
    elif "(VKAPI_PTR" in body:
        name = re.search(r"\*(\w+)\)", body).group(1)
    elif body.startswith("static const"):
        name = re.match(r"static const \w+ (\w+)", body).group(1)
    else:
        name = re.search(r"(\w+);$", body).group(1)
    by_name.setdefault(name, len(kept))
    kept.append(body)

used = re.sub(r"X\((\w+)\)", r"PFN_\1", used)
wanted, words, queue = set(), set(), re.findall(r"\w+", used)
while queue:
    word = queue.pop()
    if word in words:
        continue
    words.add(word)
    at = by_name.get(word)
    if at is None or at in wanted:
        continue
    wanted.add(at)
    # An enum's own members ask for nothing.
    if at not in members:
        queue += re.findall(r"\w+", kept[at])

out = []
for at in sorted(wanted):
    body = kept[at]
    if at in members:
        lines = body.split("\n")
        body = "\n".join(
            line for line in lines
            if not (m := re.match(r"\s*(\w+)\s*=", line)) or m.group(1) in words or "_MAX_ENUM" in m.group(1))
    for system, word in (("defined(_WIN32)", "Win32"), ("defined(__linux__) && !defined(__ANDROID__)", "Xlib"), ("defined(__ANDROID__)", "Android")):
        if word in body and at not in members:
            body = f"#if {system}\n{body}\n#endif"
    out.append(body)
platform = re.sub(r"/\*.*?\*/|//[^\n]*", "", platform, flags=re.S)
text = ("/* Vulkan as runtime/gpu_vulkan.c uses it, cut out of Khronos' headers by\n"
        " * tools/vulkan_header.py; do not change it by hand.\n *\n"
        " * Copyright 2014-2024 The Khronos Group Inc.\n * SPDX-License-Identifier: Apache-2.0\n */\n"
        "#ifndef VULKAN_MIN_H\n#define VULKAN_MIN_H\n" + platform + "\n"
        "#define VK_DEFINE_HANDLE(object) typedef struct object##_T* object;\n"
        "#define VK_DEFINE_NON_DISPATCHABLE_HANDLE(object) typedef struct object##_T* object;\n"
        "#define VK_NULL_HANDLE NULL\n" + "\n".join(out) + "\n#endif\n")
text = re.sub(r"[ \t]+\n", "\n", re.sub(r"\n{3,}", "\n\n", text))
(root / "vendor/vulkan_min.h").write_text(text, newline="\n")
print("vendor/vulkan_min.h:", text.count("\n"), "lines")
