import re
from typing import NewType

PlanId = NewType("PlanId", str)
ItemId = NewType("ItemId", str)

KEY = re.compile(r"[a-z0-9][a-z0-9-]{0,39}")