# 船舶資料查詢 Dashboard - 實作計劃

## 專案概述

建立一個團隊可共用的 Dashboard，用於查詢船舶基本資料和航線靠港訊息。

## User Review Required

> [!IMPORTANT]
> **資料來源限制說明**
> 
> 經過研究，**aisstream.io 免費 API** 僅提供以下資料：
> - ✅ IMO 號碼、船名、呼號 (Call Sign)
> - ✅ 船舶類型、尺寸
> - ✅ 即時位置、航向、航速
> - ✅ 目的地 (Destination)
> - ❌ **不提供**：船東、建造年份、船廠名稱、歷史靠港記錄
> 
> **您需要的以下資料無法從 aisstream.io 取得：**
> - 船東 (Owner)
> - Built Year (建造年份)
> - Shipyard name (船廠名稱)
> - 過去一個月靠港紀錄
> - 未來一個月靠港規劃

---

> [!WARNING]
> **建議的替代方案**
> 
> 1. **方案 A - 混合方案（推薦）**
>    - 使用 aisstream.io 取得即時 AIS 資料
>    - 從 IHS 網站手動匯出船舶詳細資料 (CSV/Excel)
>    - Dashboard 讀取匯出的檔案 + 即時 API 資料
> 
> 2. **方案 B - 純 CSV 匯入**
>    - 從 IHS 網站手動匯出所有需要的資料
>    - Dashboard 只讀取匯出的檔案，不使用 API
>    - 優點：資料完整；缺點：需定期手動更新
> 
> 3. **方案 C - 付費 API**
>    - 使用 VesselFinder API 或 Datalastic API（付費）
>    - 可取得完整資料，包含歷史靠港記錄

---

## 請確認

請選擇您希望的方案：
- [ ] 方案 A - 混合方案（aisstream.io + IHS CSV 匯入）
- [ ] 方案 B - 純 CSV 匯入
- [ ] 方案 C - 考慮付費 API

---

## 方案 A 實作計劃（假設選擇此方案）

### 技術架構

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   Streamlit     │────▶│  Python Backend  │────▶│  aisstream.io   │
│   Dashboard     │     │                  │     │  WebSocket API  │
└─────────────────┘     └──────────────────┘     └─────────────────┘
                              │
                              ▼
                        ┌──────────────────┐
                        │   CSV/Excel      │
                        │  (IHS Export)    │
                        └──────────────────┘
```

### 專案結構

```
d:\AntiGravity\IHS\
├── app.py                    # [NEW] Streamlit 主程式
├── config.py                 # [NEW] 配置檔（API Key 等）
├── requirements.txt          # [NEW] 依賴套件
├── modules/
│   ├── __init__.py          # [NEW]
│   ├── ais_client.py        # [NEW] AIS WebSocket 連接模組
│   └── data_loader.py       # [NEW] CSV 資料載入模組
├── data/
│   └── vessel_data.csv      # [NEW] IHS 匯出的船舶資料範本
└── .env                     # [NEW] 環境變數（API Key）
```

---

### 功能設計

#### 1. 首頁 - 船舶搜尋
- 輸入框：船名或 IMO 號碼
- 搜尋按鈕

#### 2. 船舶基本資料卡片
| 欄位 | 資料來源 |
|-----|---------|
| IMO | aisstream.io / CSV |
| 船名 | aisstream.io / CSV |
| 船東 | CSV (IHS 匯出) |
| 船舶類型 | aisstream.io / CSV |
| Built Year | CSV (IHS 匯出) |
| Status | aisstream.io (即時) |
| Shipyard name | CSV (IHS 匯出) |

#### 3. 航線靠港資訊
| 欄位 | 資料來源 |
|-----|---------|
| 過去一個月靠港紀錄 | CSV (IHS 匯出) |
| 未來一個月靠港規劃 | CSV (IHS 匯出) |
| 當前位置 | aisstream.io (即時) |
| 目的地 | aisstream.io (即時) |

---

### CSV 匯入格式規範

Dashboard 將讀取以下格式的 CSV 檔案：

```csv
IMO,VesselName,Owner,VesselType,BuiltYear,Shipyard,Flag,GrossTonnage
9353333,KV FARM,Example Shipping Co,Bulk Carrier,2015,Hyundai Heavy Industries,Norway,45000
```

靠港記錄 CSV：
```csv
IMO,PortName,Country,ArrivalDate,DepartureDate,Type
9353333,Singapore,Singapore,2024-12-01,2024-12-03,Historical
9353333,Hong Kong,China,2024-12-25,2024-12-27,Scheduled
```

---

## Verification Plan

### 自動測試
- 驗證 aisstream.io WebSocket 連接
- 驗證 CSV 載入功能

### 手動測試
1. 啟動 Dashboard：執行 `streamlit run app.py`
2. 在搜尋框輸入船名或 IMO
3. 確認顯示船舶基本資料
4. 確認顯示靠港記錄（如有 CSV 資料）

