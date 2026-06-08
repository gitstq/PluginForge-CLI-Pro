<div align="center">

# 🔧 PluginForge-CLI

**轻量级AI插件脚手架与生命周期管理CLI引擎**

[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-success.svg)]()
[![Cross-Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)]()

**[简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [English](README.md)**

> 🚀 一键创建标准AI插件项目 · 多格式清单验证 · 沙箱隔离测试 · 本地插件注册管理

</div>

---

## 🎉 项目介绍

**PluginForge-CLI** 是一款专为 AI Agent / LLM 生态设计的轻量级插件脚手架与生命周期管理 CLI 引擎。它覆盖了从插件创建、格式校验、沙箱测试到本地注册管理的完整工具链，帮助开发者快速、规范地构建标准化 AI 插件项目。

### 💡 灵感来源

2026 年，GitHub Trending 上涌现了大量 AI 插件生态项目——OpenAI Codex Plugins、MCP Server、各类 Agent 插件框架层出不穷。然而我们发现，开发者普遍面临以下痛点：

- **工具碎片化**：每种插件格式都有自己的脚手架和验证工具，来回切换成本极高
- **厂商绑定**：现有工具大多绑定特定 LLM 厂商，跨平台兼容性差
- **依赖地狱**：动辄需要安装数十个第三方包，环境配置繁琐

PluginForge-CLI 因此诞生——100% 独立自研，零外部依赖，致力于成为 AI 插件开发者的"瑞士军刀"。

### 🔥 自研差异化亮点

- **🌐 多格式支持**：同时支持 PluginForge、Codex Plugin、MCP Server、OpenAPI 四种主流插件格式，一个工具搞定全部
- **🧪 沙箱隔离测试**：每个插件在独立沙箱中运行测试，互不干扰，安全可靠
- **📦 本地注册中心**：内置插件注册、索引与版本管理，无需依赖远程服务，离线也能用
- **⚡ 零外部依赖**：纯 Python 标准库实现，`pip install` 都不需要，克隆即用
- **🎯 多 LLM 后端兼容**：不绑定任何特定 LLM 厂商，支持 OpenAI / Claude / GLM / DeepSeek / Qwen 等主流大模型

---

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🔧 **一键脚手架** | `pluginforge create` 快速创建标准插件项目，内置 4 种模板开箱即用 |
| ✅ **多格式验证** | 支持 PluginForge / Codex Plugin / MCP Server / OpenAPI 四种格式校验 |
| 🧪 **沙箱隔离测试** | 每个插件在独立沙箱中运行测试，自动完成语法检查与入口点验证 |
| 📦 **本地注册中心** | 内置插件注册、索引、版本管理，轻松管理已安装插件 |
| 📤 **一键导出打包** | 一键导出为 ZIP 分发包，方便分发与部署 |
| 🏗️ **4 种项目模板** | Python 插件 / TypeScript 插件 / MCP Server / Codex Plugin |
| ⚡ **零外部依赖** | 纯 Python 标准库实现，跨平台兼容 Windows、macOS、Linux |
| 🌐 **多 LLM 后端** | 兼容 OpenAI / Claude / GLM / DeepSeek / Qwen 等主流大模型 |

---

## 🚀 快速开始

### 📋 环境要求

- **Python 3.8+**（无需安装任何第三方依赖）
- **操作系统**：Windows / macOS / Linux 均可

### 📥 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/PluginForge-CLI.git
cd PluginForge-CLI

# 无需安装依赖，直接运行
python pluginforge.py --help
```

### 🏃 本地启动

```bash
# 1. 查看可用模板
python pluginforge.py templates

# 2. 创建一个 Python 插件
python pluginforge.py create my-awesome-plugin --template pluginforge-python --description "我的第一个 AI 插件"

# 3. 验证插件格式
python pluginforge.py validate ./my-awesome-plugin

# 4. 在沙箱中测试
python pluginforge.py test ./my-awesome-plugin --cleanup

# 5. 注册到本地注册中心
python pluginforge.py register ./my-awesome-plugin

# 6. 查看已注册插件
python pluginforge.py list

# 7. 导出为分发包
python pluginforge.py export ./my-awesome-plugin --output ./dist
```

---

## 📖 详细使用指南

### 🔧 创建插件

PluginForge-CLI 内置 4 种项目模板，覆盖主流 AI 插件开发场景：

```bash
# Python 插件（推荐入门使用）
python pluginforge.py create my-plugin --template pluginforge-python

# TypeScript 插件
python pluginforge.py create my-ts-plugin --template pluginforge-typescript

# MCP Server（Model Context Protocol）
python pluginforge.py create my-mcp --template mcp-server-python

# Codex Plugin（OpenAI Codex 兼容格式）
python pluginforge.py create my-codex --template codex-plugin
```

**创建参数说明**：

| 参数 | 说明 | 示例 |
|------|------|------|
| `--template` | 模板类型 | `pluginforge-python` |
| `--description` | 插件描述 | `"一个天气查询插件"` |
| `--version` | 初始版本号 | `0.1.0` |
| `--author` | 作者名称 | `张三` |
| `--tags` | 标签（逗号分隔） | `weather,api,ai` |
| `--output` | 输出目录 | `./plugins` |

### ✅ 验证插件

验证引擎会自动检测插件目录中的清单文件，并根据对应格式标准进行校验：

```bash
# 基本验证
python pluginforge.py validate ./my-plugin

# JSON 格式输出（适合 CI/CD 流水线集成）
python pluginforge.py validate ./my-plugin --json
```

验证引擎会检查以下内容：
- ✅ 清单文件格式与必填字段完整性
- ✅ 入口点文件是否存在
- ✅ README / .gitignore / LICENSE 等标准文件
- ⚠️ 可选字段缺失与最佳实践建议

### 🧪 沙箱隔离测试

每个插件在独立沙箱中运行测试，确保测试环境与开发环境完全隔离：

```bash
# 测试并保留沙箱（便于调试）
python pluginforge.py test ./my-plugin

# 测试后自动清理沙箱
python pluginforge.py test ./my-plugin --cleanup

# 查看所有沙箱实例
python pluginforge.py sandbox list

# 清理指定沙箱
python pluginforge.py sandbox cleanup <name>

# 清理全部沙箱
python pluginforge.py sandbox cleanup-all
```

### 📦 本地注册管理

内置本地插件注册中心，轻松管理已安装的插件：

```bash
# 注册插件到本地
python pluginforge.py register ./my-plugin

# 查看已注册插件列表
python pluginforge.py list

# 注销已注册插件
python pluginforge.py unregister my-plugin
```

### 📤 导出打包

一键将插件导出为 ZIP 分发包，方便分发和部署：

```bash
# 导出为 ZIP 包
python pluginforge.py export ./my-plugin --output ./dist --format zip
```

### ⚙️ 配置管理

灵活管理 PluginForge 的运行配置：

```bash
# 查看当前配置
python pluginforge.py config

# 修改配置项
python pluginforge.py config set default_format mcp-server

# 重置为默认配置
python pluginforge.py config reset

# 初始化运行环境
python pluginforge.py config init
```

### ℹ️ 查看环境信息

快速了解当前 PluginForge 的运行环境与配置状态：

```bash
python pluginforge.py info
```

---

## 💡 设计思路与迭代规划

### 🎨 设计理念

1. **零依赖原则**：纯 Python 标准库实现，彻底消除环境配置障碍，克隆仓库即可使用
2. **格式中立**：不绑定任何特定 LLM 厂商，支持多种插件标准，让开发者自由选择
3. **安全隔离**：沙箱机制确保测试环境与开发环境完全分离，避免污染
4. **渐进式复杂度**：简单场景零配置开箱即用，复杂场景按需扩展

### 🛠️ 技术选型

| 组件 | 选择 | 原因 |
|------|------|------|
| 语言 | Python 3.8+ | 最大兼容性，AI 生态主流语言 |
| 依赖 | 零外部依赖 | 降低使用门槛，避免版本冲突 |
| 清单格式 | JSON | 通用、可读、工具链支持完善 |
| 配置存储 | `~/.pluginforge/` | 遵循 XDG 规范，用户隔离 |

### 🗺️ 迭代规划

- [ ] **v1.1**：插件间依赖解析与自动安装
- [ ] **v1.2**：远程插件仓库支持（GitHub Registry）
- [ ] **v1.3**：插件热重载与运行时监控
- [ ] **v2.0**：可视化 TUI 仪表盘（插件市场、统计面板）
- [ ] **v2.1**：Web UI 管理界面
- [ ] **v2.2**：插件安全沙箱（权限控制、资源限制）

---

## 📦 打包与部署指南

### 🔧 作为 CLI 工具直接使用

```bash
# 从源码直接运行
git clone https://github.com/gitstq/PluginForge-CLI.git
cd PluginForge-CLI
python pluginforge.py <command>
```

### 📦 作为 Python 包安装

```bash
# 从源码安装
git clone https://github.com/gitstq/PluginForge-CLI.git
cd PluginForge-CLI
pip install .

# 安装后可直接使用命令
pluginforge <command>
```

### 🔑 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `NO_COLOR` | 禁用彩色终端输出 | 未设置（即启用彩色） |
| `PLUGINFORGE_HOME` | 自定义配置目录路径 | `~/.pluginforge` |

---

## 🤝 贡献指南

我们欢迎并感谢所有形式的贡献！无论是提交 Bug、改进文档还是贡献代码，请阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 了解详细流程。

### 📝 提交规范

遵循 Angular 提交规范：

```
feat: 新增功能
fix: 修复问题
docs: 文档更新
refactor: 代码重构
test: 测试相关
chore: 构建/工具链相关
```

### 🐛 Issue 反馈

提交 Issue 时请尽量包含以下信息，以便我们快速定位问题：

- PluginForge-CLI 版本号
- Python 版本号
- 操作系统及版本
- 问题复现步骤
- 期望行为 vs 实际行为

---

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源，可自由使用、修改和分发。

---

<div align="center">

**PluginForge-CLI** · Built with ❤️ by the PluginForge Team

**零依赖 · 纯 Python · 跨平台**

</div>
