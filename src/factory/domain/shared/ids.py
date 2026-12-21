import os
import time
import uuid
from typing import NewType

PlanId = NewType("PlanId", uuid.UUID)
ItemId = NewType("ItemId", uuid.UUID)


def new_id() -> uuid.UUID:
    """A UUIDv7: random, but sorts by creation time to the millisecond."""
    ms = time.time_ns() // 1_000_000
    value = (ms << 80) | int.from_bytes(os.urandom(10))  # 48-bit time, then random bits
    value = (value & ~(0xF << 76)) | (0x7 << 76)  # version 7
    value = (value & ~(0x3 << 62)) | (0x2 << 62)  # standard variant
    return uuid.UUID(int=value)
