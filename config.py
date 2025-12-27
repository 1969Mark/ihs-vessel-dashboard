# ==========================================================
# 1. Configuration
# ==========================================================

"""
IHS Dashboard Configuration
配置檔案 - 集中管理所有配置值
"""

import os
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class AISStreamConfig:
    """AISStream API 配置"""
    API_KEY: str = os.getenv("AISSTREAM_API_KEY", "")
    WEBSOCKET_URL: str = "wss://stream.aisstream.io/v0/stream"
    # 全球範圍的 bounding box
    GLOBAL_BOUNDING_BOX: list = None
    
    def __post_init__(self) -> None:
        object.__setattr__(self, 'GLOBAL_BOUNDING_BOX', [[[-90, -180], [90, 180]]])


@dataclass(frozen=True)
class FileConfig:
    """檔案路徑配置"""
    VESSEL_DATA_CSV: str = "data/vessel_data.csv"
    PORT_CALLS_CSV: str = "data/port_calls.csv"


@dataclass(frozen=True)
class UIConfig:
    """UI 配置"""
    PAGE_TITLE: str = "🚢 IHS Vessel Dashboard"
    PAGE_ICON: str = "🚢"
    LAYOUT: str = "wide"


# ==========================================================
# 2. Navigation Status Mapping
# ==========================================================

NAVIGATION_STATUS: dict[int, str] = {
    0: "Under way using engine",
    1: "At anchor",
    2: "Not under command",
    3: "Restricted manoeuverability",
    4: "Constrained by her draught",
    5: "Moored",
    6: "Aground",
    7: "Engaged in Fishing",
    8: "Under way sailing",
    9: "Reserved for future",
    10: "Reserved for future",
    11: "Power-driven vessel towing astern",
    12: "Power-driven vessel pushing ahead",
    13: "Reserved for future",
    14: "AIS-SART active",
    15: "Not defined"
}

SHIP_TYPES: dict[int, str] = {
    20: "Wing in ground",
    30: "Fishing",
    31: "Towing",
    32: "Towing (large)",
    33: "Dredging",
    34: "Diving ops",
    35: "Military ops",
    36: "Sailing",
    37: "Pleasure Craft",
    40: "High speed craft",
    50: "Pilot Vessel",
    51: "Search and Rescue",
    52: "Tug",
    53: "Port Tender",
    54: "Anti-pollution",
    55: "Law Enforcement",
    60: "Passenger",
    70: "Cargo",
    71: "Cargo - Hazardous A",
    72: "Cargo - Hazardous B",
    73: "Cargo - Hazardous C",
    74: "Cargo - Hazardous D",
    80: "Tanker",
    81: "Tanker - Hazardous A",
    82: "Tanker - Hazardous B",
    83: "Tanker - Hazardous C",
    84: "Tanker - Hazardous D",
    90: "Other Type"
}


# ==========================================================
# 3. Global Config Instances
# ==========================================================

CONFIG_AIS = AISStreamConfig()
CONFIG_FILE = FileConfig()
CONFIG_UI = UIConfig()
