# 台北牙醫診所地圖

線上版：https://maskywg.github.io/taipei-dental-map/

台北市健保特約牙醫診所地圖。個人製作，非政府或健保署官方網站。

## 資料範圍
- 僅含健保特約牙醫診所，不含自費診所及醫院牙科。
- 整理日期 2026-11-26，不會自動更新。看診時段為健保登錄資料，就診前請先電話確認。
- 座標由地址比對門牌資料取得，少數位置僅供參考。

## 資料與圖資來源
- 衛生福利部中央健康保險署「健保特約醫事機構-診所」 https://data.gov.tw/dataset/39283
- 臺北市政府民政局「臺北市門牌位置數值資料」 https://data.gov.tw/dataset/155472
- 以上依政府資料開放授權條款第 1 版使用
- 底圖：OpenFreeMap © OpenMapTiles，資料 © OpenStreetMap contributors
- 地圖引擎：MapLibre GL JS

## 更新資料
下載上述兩個 CSV，分別命名為 `nhi_clinic.csv`、`doorplate.csv` 放在同一資料夾，
修改 `build_data.py` 裡的日期後執行：

    python3 build_data.py <CSV 資料夾> clinics.json
