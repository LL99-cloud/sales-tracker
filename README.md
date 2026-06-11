# 業績追蹤儀表板

純靜態網頁的業務業績追蹤儀表板，可直接架在 GitHub Pages 上，不需要任何後端或資料庫。

## 功能

- **團隊總覽卡片**：年度目標、累計業績、達成率、進度狀態（超前／接近／落後）
- **每月趨勢圖**：當月業績長條圖＋累計業績折線＋目標步調虛線
- **分組達成率**：各分組（北區、中區…）達成率比較
- **業務排行榜**：依達成率排名，支援分組篩選、姓名搜尋、點欄位標題排序

## 如何更新業績資料

所有資料都在 [data.js](data.js) 一個檔案裡，更新流程：

1. 打開 `data.js`
2. 修改對應業務的 `monthly` 陣列（單位：元）
   - 還沒到的月份填 `null`（不要填 `0`，`0` 代表該月業績掛零）
3. 更新最上方的 `updatedAt` 日期
4. 存檔後 push 到 GitHub：

   ```
   git add data.js
   git commit -m "更新 6 月業績"
   git push
   ```

幾秒到一分鐘後，網站就會自動顯示新資料。

### 新增／移除業務

在 `salespeople` 陣列中新增或刪除一筆即可，格式：

```js
{ name: "姓名", group: "分組", yearTarget: 10000000,
  monthly: [null, null, null, null, null, null, null, null, null, null, null, null] }
```

### 換新年度

把 `year` 改成新年度、`monthly` 全部重設為 `null`、更新各人 `yearTarget` 即可。
（建議先把舊年度的 `data.js` 另存一份，例如 `data-2026.js` 留檔。）

## 部署到 GitHub Pages

1. 在 GitHub 建立一個新 repository（例如 `sales-tracker`）
2. 把這個資料夾的檔案 push 上去：

   ```
   git remote add origin https://github.com/<你的帳號>/sales-tracker.git
   git branch -M main
   git push -u origin main
   ```

3. 到 repo 的 **Settings → Pages**，Source 選 **Deploy from a branch**，
   Branch 選 `main`、資料夾選 `/ (root)`，按 Save
4. 約一分鐘後，網站會出現在 `https://<你的帳號>.github.io/sales-tracker/`

> **隱私提醒**：GitHub Pages 網站是公開的，任何知道網址的人都看得到業績資料。
> 如果資料敏感，建議把 repository 設為 **Private** 並改用付費方案的私有 Pages，
> 或至少不要把網址外流。

## 本機預覽

直接用瀏覽器打開 `index.html` 即可（資料用 `<script>` 載入，不受 file:// 限制）。

## 技術說明

- 純 HTML / CSS / JavaScript，無需建置工具
- 圖表使用 [Chart.js](https://www.chartjs.org/)（CDN 載入）
- 響應式設計，手機也能瀏覽
