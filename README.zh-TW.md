<div align="center">

# 🔧 PluginForge-CLI

**輕量級 AI 插件腳手架與生命週期管理 CLI 引擎**

[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-success.svg)]()
[![Cross-Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)]()

**[简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [English](README.md)**

> 🚀 一鍵建立標準 AI 插件專案 · 多格式清單驗證 · 沙箱隔離測試 · 本地插件註冊管理

</div>

---

## 🎉 專案介紹

**PluginForge-CLI** 是一款輕量級 AI 插件腳手架與生命週期管理 CLI 引擎，專為 AI Agent / LLM 生態系統所設計。它提供了從插件建立、格式驗證、沙箱測試到本地註冊管理的完整工具鏈，協助開發者快速建構標準化的 AI 插件。

### 💡 靈感來源

靈感源自 2026 年 GitHub Trending 上蓬勃發展的 AI 插件生態趨勢（OpenAI Codex Plugins、MCP Server 等），我們發現開發者亟需一個統一的、不綁定特定 LLM 廠商的插件開發管理工具。PluginForge-CLI 於焉誕生——100% 獨立自研，零外部依賴。

### 🔥 自研差異化亮點

- **🌐 多格式支援**：同時支援 PluginForge、Codex Plugin、MCP Server、OpenAPI 四種插件格式
- **🧪 沙箱隔離測試**：每個插件在獨立沙箱中運行測試，互不干擾
- **📦 本地註冊中心**：內建插件註冊 / 索引 / 版本管理，無需遠端服務
- **⚡ 零外部依賴**：純 Python 標準函式庫實作，無需安裝任何第三方套件
- **🎯 多 LLM 後端相容**：不綁定特定 LLM，支援 OpenAI / Claude / GLM / DeepSeek / Qwen 等

---

## ✨ 核心特性

| 特性 | 說明 |
|------|------|
| 🔧 **一鍵腳手架** | `pluginforge create` 快速建立標準插件專案，支援 4 種模板 |
| ✅ **多格式驗證** | 支援 PluginForge / Codex Plugin / MCP Server / OpenAPI 格式校驗 |
| 🧪 **沙箱測試** | 隔離環境測試插件，自動語法檢查、進入點驗證 |
| 📦 **本地註冊** | 內建插件註冊中心，管理已安裝的插件 |
| 📤 **匯出打包** | 一鍵匯出為 ZIP 分發包 |
| 🏗️ **4 種模板** | Python 插件 / TypeScript 插件 / MCP Server / Codex Plugin |
| ⚡ **零依賴** | 純 Python 標準函式庫，跨平台相容 |
| 🌐 **多 LLM** | 相容 OpenAI / Claude / GLM / DeepSeek / Qwen |

---

## 🚀 快速開始

### 📋 環境需求

- **Python 3.8+**（無需任何第三方依賴）
- **作業系統**：Windows / macOS / Linux

### 📥 安裝方式

```bash
# 克隆倉庫
git clone https://github.com/gitstq/PluginForge-CLI.git
cd PluginForge-CLI

# 無需安裝依賴，直接執行
python pluginforge.py --help
```

### 🎯 基本操作

```bash
# 1. 查看可用模板
python pluginforge.py templates

# 2. 建立一個 Python 插件
python pluginforge.py create my-awesome-plugin --template pluginforge-python --description "My first AI plugin"

# 3. 驗證插件
python pluginforge.py validate ./my-awesome-plugin

# 4. 在沙箱中測試
python pluginforge.py test ./my-awesome-plugin --cleanup

# 5. 註冊到本地
python pluginforge.py register ./my-awesome-plugin

# 6. 查看已註冊插件
python pluginforge.py list

# 7. 匯出為分發包
python pluginforge.py export ./my-awesome-plugin --output ./dist
```

---

## 📖 詳細使用指南

### 🔧 建立插件

PluginForge-CLI 提供 4 種內建模板：

```bash
# Python 插件（推薦入門）
python pluginforge.py create my-plugin --template pluginforge-python

# TypeScript 插件
python pluginforge.py create my-ts-plugin --template pluginforge-typescript

# MCP Server（Model Context Protocol）
python pluginforge.py create my-mcp --template mcp-server-python

# Codex Plugin（OpenAI Codex 相容）
python pluginforge.py create my-codex --template codex-plugin
```

**建立參數**：

| 參數 | 說明 | 範例 |
|------|------|------|
| `--template` | 模板類型 | `pluginforge-python` |
| `--description` | 插件描述 | `"A weather plugin"` |
| `--version` | 初始版本 | `0.1.0` |
| `--author` | 作者 | `Your Name` |
| `--tags` | 標籤（逗號分隔） | `weather,api,ai` |
| `--output` | 輸出目錄 | `./plugins` |

### ✅ 驗證插件

```bash
# 基本驗證
python pluginforge.py validate ./my-plugin

# JSON 格式輸出（適合 CI/CD）
python pluginforge.py validate ./my-plugin --json
```

驗證引擎會檢查：
- ✅ 清單檔案格式與必填欄位
- ✅ 進入點檔案是否存在
- ✅ README / .gitignore / LICENSE 檔案
- ⚠️ 可選欄位與最佳實踐建議

### 🧪 沙箱測試

```bash
# 測試並保留沙箱
python pluginforge.py test ./my-plugin

# 測試後自動清理沙箱
python pluginforge.py test ./my-plugin --cleanup

# 管理沙箱實例
python pluginforge.py sandbox list
python pluginforge.py sandbox cleanup <name>
python pluginforge.py sandbox cleanup-all
```

### 📋 本地註冊管理

```bash
# 註冊插件
python pluginforge.py register ./my-plugin

# 查看已註冊插件
python pluginforge.py list

# 移除註冊
python pluginforge.py unregister my-plugin
```

### 📤 匯出打包

```bash
# 匯出為 ZIP 壓縮包
python pluginforge.py export ./my-plugin --output ./dist --format zip
```

### ⚙️ 環境設定

```bash
# 查看設定
python pluginforge.py config

# 修改設定
python pluginforge.py config set default_format mcp-server

# 重置設定
python pluginforge.py config reset

# 初始化環境
python pluginforge.py config init
```

### ℹ️ 查看環境資訊

```bash
python pluginforge.py info
```

---

## 💡 設計思路與迭代規劃

### 🎨 設計理念

1. **零依賴原則**：純 Python 標準函式庫實作，消除環境配置障礙
2. **格式中立**：不綁定特定 LLM 廠商，支援多種插件標準
3. **安全隔離**：沙箱機制確保測試環境與開發環境分離
4. **漸進式複雜度**：簡單情境零配置，複雜情境可擴充

### 🛠️ 技術選型

| 元件 | 選擇 | 原因 |
|------|------|------|
| 語言 | Python 3.8+ | 最大相容性，AI 生態主流語言 |
| 依賴 | 零外部依賴 | 降低使用門檻，避免版本衝突 |
| 清單格式 | JSON | 通用、可讀、工具鏈支援完善 |
| 設定儲存 | ~/.pluginforge/ | 遵循 XDG 規範，使用者隔離 |

### 🗺️ 迭代規劃

- [ ] **v1.1**：插件間依賴解析與自動安裝
- [ ] **v1.2**：遠端插件倉庫支援（GitHub Registry）
- [ ] **v1.3**：插件熱重載與執行期監控
- [ ] **v2.0**：視覺化 TUI 儀表板（插件市集、統計面板）
- [ ] **v2.1**：Web UI 管理介面
- [ ] **v2.2**：插件安全沙箱（權限控制、資源限制）

---

## 📦 打包與部署指南

### 🔧 作為 CLI 工具使用

```bash
# 直接從原始碼執行
git clone https://github.com/gitstq/PluginForge-CLI.git
cd PluginForge-CLI
python pluginforge.py <command>
```

### 🐍 作為 Python 套件安裝

```bash
# 從原始碼安裝
git clone https://github.com/gitstq/PluginForge-CLI.git
cd PluginForge-CLI
pip install .

# 安裝後可直接使用
pluginforge <command>
```

### 🌍 環境變數

| 變數 | 說明 | 預設值 |
|------|------|--------|
| `NO_COLOR` | 停用彩色輸出 | 未設定 |
| `PLUGINFORGE_HOME` | 自訂設定目錄 | `~/.pluginforge` |

---

## 🤝 貢獻指南

我們歡迎並感謝所有形式的貢獻！請閱讀 [CONTRIBUTING.md](CONTRIBUTING.md) 了解詳情。

### 📝 提交規範

遵循 Angular 提交規範：

```
feat: 新增功能
fix: 修復問題
docs: 文件更新
refactor: 程式碼重構
test: 測試相關
chore: 建置 / 工具鏈相關
```

### 🐛 Issue 回報

提交 Issue 時請包含：
- PluginForge-CLI 版本
- Python 版本
- 作業系統
- 重現步驟
- 預期行為 vs 實際行為

---

## 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

---

<div align="center">

**PluginForge-CLI** · Built with ❤️ by the PluginForge Team

**Zero Dependencies · Pure Python · Cross-Platform**

</div>
