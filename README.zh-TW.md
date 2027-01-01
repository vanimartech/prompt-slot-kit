# Prompt Slot Kit

把亂成一團的提示詞，整理成能檢查、能搜尋、能直接套用的資料庫。

由 [vanimartech](https://github.com/vanimartech) 製作與維護。[English](README.md)

## 要解決的問題

一開始只有五則，現在有八十則。空格有四種標法，兩則內容幾乎一樣，還有人把留著「[CITY]」的版本直接送出去。

## 它會做什麼

- 整個提示詞庫就是一個 Markdown 檔，看得懂也改得動
- 找出用【名稱】、[NAME]、<first-name> 或 ______ 標示的空格
- 有名稱的統一改成 `{{名稱}}`，段落標題不會動到
- 支援預設值：`{{季節|初春}}`
- 找出重複標題、幾乎相同的內容、壞掉的欄位，以及空格不見的英文
- 可以填一則，也可以用 CSV 一列產生一則；缺值就不輸出

## 快速開始

```bash
python scripts/slots.py check examples/messy.md
python scripts/slots.py fill examples/library.md "window seat" --csv examples/cities.csv
```

需要 Python 3.9 以上，不必安裝其他東西。提示詞不會離開你的電腦。

## 當成 AI 技能使用

把整個資料夾複製到任何能讀 `SKILL.md` 的 AI 代理人技能目錄，然後說：「整理我的提示詞庫，告訴我哪幾則重複了。」

## 測試

```bash
python -m unittest discover tests
```

## 限制

它檢查的是結構，不是好壞，無法判斷提示詞的產出品質。相似度靠字面比對，意思相同但寫法不同的兩則不會被抓到。

## 原創聲明

程式、文字與範例都是為這個專案撰寫，沒有附帶第三方的程式或素材。

## 授權

MIT，見 [LICENSE](LICENSE)。
