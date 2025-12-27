# ==========================================================
# Data Loader Module
# CSV 資料載入模組
# ==========================================================

"""
載入從 IHS 匯出的船舶資料和靠港記錄 CSV 檔案
"""

import os
import pandas as pd
from dataclasses import dataclass
from typing import Optional
from datetime import datetime, timedelta


# ==========================================================
# 1. Data Types
# ==========================================================

@dataclass
class VesselInfo:
    """船舶基本資料（來自 IHS CSV）"""
    imo: int
    vessel_name: str
    owner: str
    vessel_type: str
    built_year: int
    shipyard: str
    flag: str
    gross_tonnage: float
    
    
@dataclass  
class PortCall:
    """靠港記錄"""
    imo: int
    port_name: str
    country: str
    arrival_date: datetime
    departure_date: Optional[datetime]
    call_type: str  # "Historical" 或 "Scheduled"


# ==========================================================
# 2. Data Loader Class
# ==========================================================

class DataLoader:
    """
    資料載入器
    
    負責讀取 CSV 檔案並提供查詢方法
    """
    
    def __init__(self, vessel_csv_path: str, port_calls_csv_path: str) -> None:
        """
        初始化資料載入器
        
        @param vessel_csv_path: 船舶資料 CSV 檔案路徑
        @param port_calls_csv_path: 靠港記錄 CSV 檔案路徑
        """
        self.vessel_csv_path = vessel_csv_path
        self.port_calls_csv_path = port_calls_csv_path
        self._vessel_df: Optional[pd.DataFrame] = None
        self._port_calls_df: Optional[pd.DataFrame] = None
        self._vessel_cache: dict[int, VesselInfo] = {}  # IMO -> VesselInfo
    
    def load_data(self) -> bool:
        """
        載入所有 CSV 資料
        
        @return: 是否成功載入
        """
        success = True
        
        # 載入船舶資料
        if os.path.exists(self.vessel_csv_path):
            try:
                self._vessel_df = pd.read_csv(self.vessel_csv_path)
                self._build_vessel_cache()
            except Exception as e:
                print(f"⚠️ 載入船舶資料失敗: {e}")
                success = False
        else:
            print(f"⚠️ 船舶資料檔案不存在: {self.vessel_csv_path}")
            self._vessel_df = pd.DataFrame()
        
        # 載入靠港記錄
        if os.path.exists(self.port_calls_csv_path):
            try:
                self._port_calls_df = pd.read_csv(self.port_calls_csv_path)
                # 轉換日期欄位
                if 'ArrivalDate' in self._port_calls_df.columns:
                    self._port_calls_df['ArrivalDate'] = pd.to_datetime(
                        self._port_calls_df['ArrivalDate'], errors='coerce'
                    )
                if 'DepartureDate' in self._port_calls_df.columns:
                    self._port_calls_df['DepartureDate'] = pd.to_datetime(
                        self._port_calls_df['DepartureDate'], errors='coerce'
                    )
            except Exception as e:
                print(f"⚠️ 載入靠港記錄失敗: {e}")
                success = False
        else:
            print(f"⚠️ 靠港記錄檔案不存在: {self.port_calls_csv_path}")
            self._port_calls_df = pd.DataFrame()
        
        return success
    
    def _build_vessel_cache(self) -> None:
        """建立船舶資料快取"""
        if self._vessel_df is None or self._vessel_df.empty:
            return
        
        for _, row in self._vessel_df.iterrows():
            try:
                imo = int(row.get('IMO', 0))
                if imo > 0:
                    self._vessel_cache[imo] = VesselInfo(
                        imo=imo,
                        vessel_name=str(row.get('VesselName', '')),
                        owner=str(row.get('Owner', '')),
                        vessel_type=str(row.get('VesselType', '')),
                        built_year=int(row.get('BuiltYear', 0)),
                        shipyard=str(row.get('Shipyard', '')),
                        flag=str(row.get('Flag', '')),
                        gross_tonnage=float(row.get('GrossTonnage', 0))
                    )
            except Exception:
                continue
    
    def search_vessel(self, query: str) -> list[VesselInfo]:
        """
        搜尋船舶
        
        @param query: 搜尋關鍵字（船名或 IMO）
        @return: 符合的船舶列表
        """
        results: list[VesselInfo] = []
        query_lower = query.lower().strip()
        
        # 嘗試以 IMO 搜尋
        try:
            imo = int(query)
            if imo in self._vessel_cache:
                results.append(self._vessel_cache[imo])
                return results
        except ValueError:
            pass
        
        # 以船名搜尋
        for vessel in self._vessel_cache.values():
            if query_lower in vessel.vessel_name.lower():
                results.append(vessel)
        
        return results
    
    def get_vessel_by_imo(self, imo: int) -> Optional[VesselInfo]:
        """
        以 IMO 取得船舶資料
        
        @param imo: IMO 號碼
        @return: VesselInfo 或 None
        """
        return self._vessel_cache.get(imo)
    
    def get_port_calls(
        self, 
        imo: int,
        past_days: int = 30,
        future_days: int = 30
    ) -> tuple[list[PortCall], list[PortCall]]:
        """
        取得船舶靠港記錄
        
        @param imo: IMO 號碼
        @param past_days: 過去幾天
        @param future_days: 未來幾天
        @return: (歷史靠港記錄, 預定靠港記錄)
        """
        historical: list[PortCall] = []
        scheduled: list[PortCall] = []
        
        if self._port_calls_df is None or self._port_calls_df.empty:
            return historical, scheduled
        
        # 過濾該船舶的記錄
        vessel_calls = self._port_calls_df[self._port_calls_df['IMO'] == imo]
        
        now = datetime.now()
        past_limit = now - timedelta(days=past_days)
        future_limit = now + timedelta(days=future_days)
        
        for _, row in vessel_calls.iterrows():
            try:
                arrival_date = row.get('ArrivalDate')
                if pd.isna(arrival_date):
                    continue
                
                departure_date = row.get('DepartureDate')
                if pd.isna(departure_date):
                    departure_date = None
                
                port_call = PortCall(
                    imo=int(row.get('IMO', 0)),
                    port_name=str(row.get('PortName', '')),
                    country=str(row.get('Country', '')),
                    arrival_date=arrival_date,
                    departure_date=departure_date,
                    call_type=str(row.get('Type', 'Historical'))
                )
                
                # 分類為歷史或預定
                if arrival_date < now and arrival_date >= past_limit:
                    historical.append(port_call)
                elif arrival_date >= now and arrival_date <= future_limit:
                    scheduled.append(port_call)
                    
            except Exception:
                continue
        
        # 排序
        historical.sort(key=lambda x: x.arrival_date, reverse=True)
        scheduled.sort(key=lambda x: x.arrival_date)
        
        return historical, scheduled
    
    def get_all_vessels(self) -> list[VesselInfo]:
        """取得所有船舶列表"""
        return list(self._vessel_cache.values())
    
    @property
    def has_vessel_data(self) -> bool:
        """是否有船舶資料"""
        return len(self._vessel_cache) > 0
    
    @property
    def has_port_calls_data(self) -> bool:
        """是否有靠港記錄"""
        return self._port_calls_df is not None and not self._port_calls_df.empty
    
    @property
    def vessel_count(self) -> int:
        """船舶數量"""
        return len(self._vessel_cache)
