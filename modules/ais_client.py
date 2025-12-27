# ==========================================================
# AIS WebSocket Client Module
# AIS 即時資料串流客戶端
# ==========================================================

"""
透過 WebSocket 連接 aisstream.io API，取得船舶即時 AIS 資料
"""

import asyncio
import json
import websockets
from dataclasses import dataclass
from typing import Optional, Callable, Any
from datetime import datetime


# ==========================================================
# 1. Data Types
# ==========================================================

@dataclass
class VesselPosition:
    """船舶位置資料"""
    mmsi: int
    imo: Optional[int]
    name: str
    call_sign: str
    latitude: float
    longitude: float
    cog: float  # Course Over Ground
    sog: float  # Speed Over Ground
    heading: int
    nav_status: int
    destination: str
    ship_type: int
    timestamp: datetime


@dataclass
class VesselStaticData:
    """船舶靜態資料"""
    mmsi: int
    imo: int
    name: str
    call_sign: str
    ship_type: int
    dimension_a: int
    dimension_b: int
    dimension_c: int
    dimension_d: int
    destination: str
    eta_month: int
    eta_day: int
    eta_hour: int
    eta_minute: int
    draught: float


# ==========================================================
# 2. AIS Client Class
# ==========================================================

class AISStreamClient:
    """
    AISStream WebSocket 客戶端
    
    用於連接 aisstream.io API 並接收即時 AIS 資料
    """
    
    def __init__(self, api_key: str, websocket_url: str = "wss://stream.aisstream.io/v0/stream") -> None:
        """
        初始化 AIS 客戶端
        
        @param api_key: aisstream.io API Key
        @param websocket_url: WebSocket URL
        """
        self.api_key = api_key
        self.websocket_url = websocket_url
        self._websocket: Optional[websockets.WebSocketClientProtocol] = None
        self._is_connected: bool = False
        self._vessel_cache: dict[int, VesselStaticData] = {}  # MMSI -> VesselStaticData
    
    async def connect(
        self,
        bounding_boxes: list[list[list[float]]],
        mmsi_filter: Optional[list[str]] = None,
        message_types: Optional[list[str]] = None,
        on_message: Optional[Callable[[dict], None]] = None
    ) -> None:
        """
        連接到 AISStream 並開始接收資料
        
        @param bounding_boxes: 地理範圍過濾器
        @param mmsi_filter: MMSI 過濾器（可選）
        @param message_types: 訊息類型過濾器（可選）
        @param on_message: 收到訊息時的回調函數
        """
        try:
            async with websockets.connect(self.websocket_url) as websocket:
                self._websocket = websocket
                self._is_connected = True
                
                # 構建訂閱訊息
                subscribe_message: dict[str, Any] = {
                    "APIKey": self.api_key,
                    "BoundingBoxes": bounding_boxes
                }
                
                if mmsi_filter:
                    subscribe_message["FiltersShipMMSI"] = mmsi_filter
                
                if message_types:
                    subscribe_message["FilterMessageTypes"] = message_types
                
                # 發送訂閱訊息
                await websocket.send(json.dumps(subscribe_message))
                
                # 接收訊息
                async for message_json in websocket:
                    message = json.loads(message_json)
                    
                    # 快取船舶靜態資料
                    if message.get("MessageType") == "ShipStaticData":
                        self._cache_static_data(message)
                    
                    if on_message:
                        on_message(message)
                        
        except websockets.exceptions.ConnectionClosed:
            self._is_connected = False
        except Exception as e:
            self._is_connected = False
            raise e
    
    def _cache_static_data(self, message: dict) -> None:
        """快取船舶靜態資料"""
        try:
            static_data = message.get("Message", {}).get("ShipStaticData", {})
            mmsi = static_data.get("UserID")
            
            if mmsi:
                self._vessel_cache[mmsi] = VesselStaticData(
                    mmsi=mmsi,
                    imo=static_data.get("ImoNumber", 0),
                    name=static_data.get("Name", "").strip(),
                    call_sign=static_data.get("CallSign", "").strip(),
                    ship_type=static_data.get("Type", 0),
                    dimension_a=static_data.get("Dimension", {}).get("A", 0),
                    dimension_b=static_data.get("Dimension", {}).get("B", 0),
                    dimension_c=static_data.get("Dimension", {}).get("C", 0),
                    dimension_d=static_data.get("Dimension", {}).get("D", 0),
                    destination=static_data.get("Destination", "").strip(),
                    eta_month=static_data.get("Eta", {}).get("Month", 0),
                    eta_day=static_data.get("Eta", {}).get("Day", 0),
                    eta_hour=static_data.get("Eta", {}).get("Hour", 0),
                    eta_minute=static_data.get("Eta", {}).get("Minute", 0),
                    draught=static_data.get("MaximumStaticDraught", 0.0)
                )
        except Exception:
            pass  # 忽略解析錯誤
    
    def get_cached_vessel(self, mmsi: int) -> Optional[VesselStaticData]:
        """取得快取的船舶資料"""
        return self._vessel_cache.get(mmsi)
    
    @property
    def is_connected(self) -> bool:
        """是否已連接"""
        return self._is_connected


# ==========================================================
# 3. Utility Functions
# ==========================================================

def parse_position_report(message: dict) -> Optional[VesselPosition]:
    """
    解析位置報告訊息
    
    @param message: AIS 訊息
    @return: VesselPosition 或 None
    """
    try:
        metadata = message.get("MetaData", {})
        position_report = message.get("Message", {}).get("PositionReport", {})
        
        if not position_report:
            return None
        
        return VesselPosition(
            mmsi=position_report.get("UserID", 0),
            imo=metadata.get("IMO"),
            name=metadata.get("ShipName", "").strip(),
            call_sign="",
            latitude=position_report.get("Latitude", 0.0),
            longitude=position_report.get("Longitude", 0.0),
            cog=position_report.get("Cog", 0.0),
            sog=position_report.get("Sog", 0.0),
            heading=position_report.get("TrueHeading", 0),
            nav_status=position_report.get("NavigationalStatus", 15),
            destination=metadata.get("Destination", ""),
            ship_type=metadata.get("ShipType", 0),
            timestamp=datetime.now()
        )
    except Exception:
        return None


def parse_static_data(message: dict) -> Optional[VesselStaticData]:
    """
    解析船舶靜態資料訊息
    
    @param message: AIS 訊息
    @return: VesselStaticData 或 None
    """
    try:
        static_data = message.get("Message", {}).get("ShipStaticData", {})
        
        if not static_data:
            return None
        
        return VesselStaticData(
            mmsi=static_data.get("UserID", 0),
            imo=static_data.get("ImoNumber", 0),
            name=static_data.get("Name", "").strip(),
            call_sign=static_data.get("CallSign", "").strip(),
            ship_type=static_data.get("Type", 0),
            dimension_a=static_data.get("Dimension", {}).get("A", 0),
            dimension_b=static_data.get("Dimension", {}).get("B", 0),
            dimension_c=static_data.get("Dimension", {}).get("C", 0),
            dimension_d=static_data.get("Dimension", {}).get("D", 0),
            destination=static_data.get("Destination", "").strip(),
            eta_month=static_data.get("Eta", {}).get("Month", 0),
            eta_day=static_data.get("Eta", {}).get("Day", 0),
            eta_hour=static_data.get("Eta", {}).get("Hour", 0),
            eta_minute=static_data.get("Eta", {}).get("Minute", 0),
            draught=static_data.get("MaximumStaticDraught", 0.0)
        )
    except Exception:
        return None
