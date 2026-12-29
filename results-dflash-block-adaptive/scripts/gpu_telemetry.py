#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Read-only AMD GPU telemetry through ADL2 PMLog (atiadlxx.dll, no admin needed).

Usage:
    python gpu_telemetry.py                 # one JSON line
    python gpu_telemetry.py --watch 2       # sample every 2 s until Ctrl+C
    python gpu_telemetry.py --csv out.csv --watch 2

Attribution / third-party notice: the ADL adapter-info / PMLog struct layouts and
sensor ids below follow AMD's ADL SDK public headers (adl_sdk.h, adl_structures.h,
adl_defines.h):

    Copyright (c) 2016 - 2022 Advanced Micro Devices, Inc. All rights reserved.

    MIT LICENSE:
    Permission is hereby granted, free of charge, to any person obtaining a copy
    of this software and associated documentation files (the "Software"), to deal
    in the Software without restriction, including without limitation the rights
    to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
    copies of the Software, and to permit persons to whom the Software is
    furnished to do so, subject to the following conditions:

    The above copyright notice and this permission notice shall be included in
    all copies or substantial portions of the Software.

    THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
    IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
    FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
    AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
    LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
    OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
    THE SOFTWARE.

This script itself is AI-generated for the RDNA3LAB experiment and is provided
under Apache-2.0 with the results repository; no AMD endorsement is implied.
"""
from __future__ import annotations

import argparse
import ctypes
import json
import sys
import time

_PMLOG_MAX = 256
_ADL_OK = 0
# ADL's iVendorID is the numeric PCI vendor id (0x1002 read as decimal 1002),
# not a bitfield to compare against 0x1002.
_AMD = 1002


class _AdapterInfo(ctypes.Structure):
    _fields_ = [
        ("iSize", ctypes.c_int), ("iAdapterIndex", ctypes.c_int),
        ("strUDID", ctypes.c_char * 256), ("iBusNumber", ctypes.c_int),
        ("iDeviceNumber", ctypes.c_int), ("iFunctionNumber", ctypes.c_int),
        ("iVendorID", ctypes.c_int), ("strAdapterName", ctypes.c_char * 256),
        ("strDisplayName", ctypes.c_char * 256), ("iPresent", ctypes.c_int),
        ("iExist", ctypes.c_int), ("strDriverPath", ctypes.c_char * 256),
        ("strDriverPathExt", ctypes.c_char * 256),
        ("strPNPString", ctypes.c_char * 256), ("iOSDisplayIndex", ctypes.c_int),
    ]


class _Sensor(ctypes.Structure):
    _fields_ = [("supported", ctypes.c_int), ("value", ctypes.c_int)]


class _PMLogData(ctypes.Structure):
    _fields_ = [("size", ctypes.c_int), ("sensors", _Sensor * _PMLOG_MAX)]


MALLOC = ctypes.WINFUNCTYPE(ctypes.c_void_p, ctypes.c_int)


def _read_sensors(ctx: ctypes.c_void_p, index: int) -> dict:
    dll = _dll
    data = _PMLogData()
    data.size = ctypes.sizeof(data)
    st = dll.ADL2_New_QueryPMLogData_Get(ctx, index, ctypes.byref(data))
    if st != _ADL_OK:
        raise RuntimeError(f"ADL2_New_QueryPMLogData_Get status={st}")
    out = {}
    for i, s in enumerate(data.sensors):
        if s.supported:
            out[i] = s.value
    return out


def _init():
    global _dll
    _dll = ctypes.WinDLL(r"C:\Windows\System32\atiadlxx.dll")
    keep = []

    @MALLOC
    def _alloc(size):
        buf = ctypes.create_string_buffer(max(1, size))
        keep.append(buf)
        return ctypes.addressof(buf)

    dll = _dll
    dll.ADL2_Main_Control_Create.restype = ctypes.c_int
    dll.ADL2_Main_Control_Create.argtypes = [MALLOC, ctypes.c_int, ctypes.POINTER(ctypes.c_void_p)]
    ctx = ctypes.c_void_p()
    st = dll.ADL2_Main_Control_Create(_alloc, 1, ctypes.byref(ctx))
    if st != _ADL_OK:
        raise RuntimeError(f"ADL2_Main_Control_Create status={st}")
    dll.ADL2_Adapter_NumberOfAdapters_Get.restype = ctypes.c_int
    dll.ADL2_Adapter_AdapterInfo_Get.restype = ctypes.c_int
    dll.ADL2_New_QueryPMLogData_Get.restype = ctypes.c_int
    dll.ADL2_Adapter_DedicatedVRAMUsage_Get.restype = ctypes.c_int
    count = ctypes.c_int()
    if dll.ADL2_Adapter_NumberOfAdapters_Get(ctx, ctypes.byref(count)) != _ADL_OK or count.value <= 0:
        raise RuntimeError("ADL reported no adapters")
    arr = (_AdapterInfo * count.value)()
    arr[0].iSize = ctypes.sizeof(_AdapterInfo)
    st = dll.ADL2_Adapter_AdapterInfo_Get(ctx, arr, ctypes.sizeof(arr))
    if st != _ADL_OK:
        raise RuntimeError(f"ADL2_Adapter_AdapterInfo_Get status={st}")
    cands = [a for a in arr if a.iVendorID == _AMD and a.iPresent]
    # one entry per physical card: first unique PCI tuple
    seen, cards = set(), []
    for a in cands:
        k = (a.iBusNumber, a.iDeviceNumber, a.iFunctionNumber)
        if k not in seen:
            seen.add(k)
            cards.append(a)
    return ctx, cards, keep


# ADLSensorType ids (adl_defines.h); names are for display only.
NAMES = {
    1: "gfx_clock_mhz", 2: "mem_clock_mhz", 8: "temp_edge_c", 9: "temp_mem_c",
    14: "fan_rpm", 15: "fan_pct", 19: "gpu_activity_pct", 23: "asic_power_w",
    27: "temp_hotspot_c", 28: "temp_gfx_c", 73: "board_power_w",
    74: "board_power_w2", 75: "power_limit_w",
}


def _sample(ctx, card: _AdapterInfo) -> dict:
    raw = _read_sensors(ctx, card.iAdapterIndex)
    named = {NAMES.get(k, f"sensor_{k}"): v for k, v in raw.items()}
    named["_adapter"] = card.strAdapterName.decode(errors="replace").strip()
    named["_adapter_index"] = card.iAdapterIndex
    named["_pci"] = f"{card.iBusNumber}:{card.iDeviceNumber}.{card.iFunctionNumber}"
    used = ctypes.c_int()
    if _dll.ADL2_Adapter_DedicatedVRAMUsage_Get(ctx, card.iAdapterIndex, ctypes.byref(used)) == _ADL_OK:
        named["vram_used_mb"] = used.value
    return named


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--watch", type=float, default=0, metavar="SECONDS", help="repeat every N seconds")
    ap.add_argument("--csv", default="", help="append one row per sample to CSV")
    a = ap.parse_args()
    ctx, cards, keep = _init()
    if not cards:
        print("no AMD adapter with PMLog", file=sys.stderr)
        return 2
    card = cards[0]
    if a.watch <= 0:
        print(json.dumps(_sample(ctx, card), ensure_ascii=False))
        return 0
    keys = None
    f = None
    if a.csv:
        f = open(a.csv, "a", newline="", encoding="utf-8")
        if f.tell() == 0:
            pass
    try:
        while True:
            s = _sample(ctx, card)
            s["ts"] = time.strftime("%Y-%m-%d %H:%M:%S")
            if f:
                ks = ["ts"] + [k for k in s if k not in ("ts", "_adapter", "_adapter_index", "_pci")]
                if keys is None:
                    keys = ks
                    f.write(",".join(keys) + "\n")
                f.write(",".join(str(s.get(k, "")) for k in keys) + "\n")
                f.flush()
            print(json.dumps(s, ensure_ascii=False), flush=True)
            time.sleep(a.watch)
    except KeyboardInterrupt:
        pass
    finally:
        if f:
            f.close()
    return 0


_dll = None

if __name__ == "__main__":
    raise SystemExit(main())
