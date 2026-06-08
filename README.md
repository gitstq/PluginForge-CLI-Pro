<div align="center">

# 🔧 PluginForge-CLI

**Lightweight AI Plugin Scaffolding & Lifecycle Management Engine**
**轻量级AI插件脚手架与生命周期管理CLI引擎**

[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-success.svg)]()
[![Cross-Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)]()

**[简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · English**

> 🚀 一键创建标准AI插件项目 · 多格式清单验证 · 沙箱隔离测试 · 本地插件注册管理
> 🚀 One-command plugin scaffolding · Multi-format manifest validation · Sandbox testing · Local registry management

</div>

---

## 🎉 项目介绍 | Project Introduction

**PluginForge-CLI** 是一款轻量级AI插件脚手架与生命周期管理CLI引擎，专为AI Agent/LLM生态设计。它提供从插件创建、格式验证、沙箱测试到本地注册管理的全链路工具链，帮助开发者快速构建标准化AI插件。

**PluginForge-CLI** is a lightweight AI plugin scaffolding and lifecycle management CLI engine designed for the AI Agent/LLM ecosystem. It provides a complete toolchain from plugin creation, format validation, sandbox testing to local registry management, helping developers quickly build standardized AI plugins.

### 💡 灵感来源 | Inspiration

灵感来源于2026年GitHub Trending上爆发的AI插件生态趋势（OpenAI Codex Plugins、MCP Server等），我们发现开发者需要一个统一的、不绑定特定LLM厂商的插件开发管理工具。PluginForge-CLI应运而生——100%独立自研，零外部依赖。

Inspired by the explosive growth of AI plugin ecosystems on GitHub Trending in 2026 (OpenAI Codex Plugins, MCP Servers, etc.), we recognized the need for a unified, vendor-agnostic plugin development tool. PluginForge-CLI was born — 100% independently developed with zero external dependencies.

### 🔥 自研差异化亮点 | Differentiation Highlights

- **🌐 多格式支持**：同时支持 PluginForge、Codex Plugin、MCP Server、OpenAPI 四种插件格式
- **🧪 沙箱隔离测试**：每个插件在独立沙箱中运行测试，互不干扰
- **📦 本地注册中心**：内置插件注册/索引/版本管理，无需远程服务
- **⚡ 零外部依赖**：纯Python标准库实现，无需安装任何第三方包
- **🎯 多LLM后端兼容**：不绑定特定LLM，支持 OpenAI / Claude / GLM / DeepSeek / Qwen 等

---

## ✨ 核心特性 | Core Features

| 特性 | 描述 |
|------|------|
| 🔧 **一键脚手架** | `pluginforge create` 快速创建标准插件项目，支持4种模板 |
| ✅ **多格式验证** | 支持 PluginForge / Codex Plugin / MCP Server / OpenAPI 格式校验 |
| 🧪 **沙箱测试** | 隔离环境测试插件，自动语法检查、入口点验证 |
| 📦 **本地注册** | 内置插件注册中心，管理已安装插件 |
| 📤 **导出打包** | 一键导出为ZIP分发包 |
| 🏗️ **4种模板** | Python插件 / TypeScript插件 / MCP Server / Codex Plugin |
| ⚡ **零依赖** | 纯Python标准库，跨平台兼容 |
| 🌐 **多LLM** | 兼容 OpenAI / Claude / GLM / DeepSeek / Qwen |

---

## 🚀 快速开始 | Quick Start

### 环境要求 | Requirements

- **Python 3.8+** （无需任何第三方依赖）
- **操作系统**：Windows / macOS / Linux

### 安装 | Installation

```bash
# 克隆仓库
git clone https://github.com/gitstq/PluginForge-CLI.git
cd PluginForge-CLI

# 无需安装依赖，直接运行
python pluginforge.py --help
```

### 基本使用 | Basic Usage

```bash
# 1. 查看可用模板
python pluginforge.py templates

# 2. 创建一个Python插件
python pluginforge.py create my-awesome-plugin --template pluginforge-python --description "My first AI plugin"

# 3. 验证插件
python pluginforge.py validate ./my-awesome-plugin

# 4. 在沙箱中测试
python pluginforge.py test ./my-awesome-plugin --cleanup

# 5. 注册到本地
python pluginforge.py register ./my-awesome-plugin

# 6. 查看已注册插件
python pluginforge.py list

# 7. 导出为分发包
python pluginforge.py export ./my-awesome-plugin --output ./dist
```

---

## 📖 详细使用指南 | Detailed Guide

### 创建插件 | Creating Plugins

PluginForge-CLI 提供 4 种内置模板：

```bash
# Python 插件（推荐入门）
python pluginforge.py create my-plugin --template pluginforge-python

# TypeScript 插件
python pluginforge.py create my-ts-plugin --template pluginforge-typescript

# MCP Server（Model Context Protocol）
python pluginforge.py create my-mcp --template mcp-server-python

# Codex Plugin（OpenAI Codex 兼容）
python pluginforge.py create my-codex --template codex-plugin
```

**创建参数**：

| 参数 | 说明 | 示例 |
|------|------|------|
| `--template` | 模板类型 | `pluginforge-python` |
| `--description` | 插件描述 | `"A weather plugin"` |
| `--version` | 初始版本 | `0.1.0` |
| `--author` | 作者 | `Your Name` |
| `--tags` | 标签（逗号分隔） | `weather,api,ai` |
| `--output` | 输出目录 | `./plugins` |

### 验证插件 | Validating Plugins

```bash
# 基本验证
python pluginforge.py validate ./my-plugin

# JSON格式输出（适合CI/CD）
python pluginforge.py validate ./my-plugin --json
```

验证引擎会检查：
- ✅ 清单文件格式与必填字段
- ✅ 入口点文件是否存在
- ✅ README / .gitignore / LICENSE 文件
- ⚠️ 可选字段与最佳实践建议

### 沙箱测试 | Sandbox Testing

```bash
# 测试并保留沙箱
python pluginforge.py test ./my-plugin

# 测试后自动清理沙箱
python pluginforge.py test ./my-plugin --cleanup

# 管理沙箱实例
python pluginforge.py sandbox list
python pluginforge.py sandbox cleanup <name>
python pluginforge.py sandbox cleanup-all
```

### 本地注册管理 | Registry Management

```bash
# 注册插件
python pluginforge.py register ./my-plugin

# 查看已注册插件
python pluginforge.py list

# 注销插件
python pluginforge.py unregister my-plugin
```

### 导出打包 | Export & Package

```bash
# 导出为ZIP包
python pluginforge.py export ./my-plugin --output ./dist --format zip
```

### 环境配置 | Configuration

```bash
# 查看配置
python pluginforge.py config

# 修改配置
python pluginforge.py config set default_format mcp-server

# 重置配置
python pluginforge.py config reset

# 初始化环境
python pluginforge.py config init
```

### 查看环境信息 | Environment Info

```bash
python pluginforge.py info
```

---

## 💡 设计思路与迭代规划 | Design & Roadmap

### 设计理念 | Design Philosophy

1. **零依赖原则**：纯Python标准库实现，消除环境配置障碍
2. **格式中立**：不绑定特定LLM厂商，支持多种插件标准
3. **安全隔离**：沙箱机制确保测试环境与开发环境分离
4. **渐进式复杂度**：简单场景零配置，复杂场景可扩展

### 技术选型 | Tech Stack

| 组件 | 选择 | 原因 |
|------|------|------|
| 语言 | Python 3.8+ | 最大兼容性，AI生态主流语言 |
| 依赖 | 零外部依赖 | 降低使用门槛，避免版本冲突 |
| 清单格式 | JSON | 通用、可读、工具链支持完善 |
| 配置存储 | ~/.pluginforge/ | 遵循XDG规范，用户隔离 |

### 迭代规划 | Roadmap

- [ ] **v1.1**：插件间依赖解析与自动安装
- [ ] **v1.2**：远程插件仓库支持（GitHub Registry）
- [ ] **v1.3**：插件热重载与运行时监控
- [ ] **v2.0**：可视化TUI仪表盘（插件市场、统计面板）
- [ ] **v2.1**：Web UI管理界面
- [ ] **v2.2**：插件安全沙箱（权限控制、资源限制）

---

## 📦 打包与部署 | Packaging & Deployment

### 作为CLI工具使用 | As a CLI Tool

```bash
# 直接从源码运行
git clone https://github.com/gitstq/PluginForge-CLI.git
cd PluginForge-CLI
python pluginforge.py <command>
```

### 作为Python包安装 | As a Python Package

```bash
# 从源码安装
git clone https://github.com/gitstq/PluginForge-CLI.git
cd PluginForge-CLI
pip install .

# 安装后可直接使用
pluginforge <command>
```

### 环境变量 | Environment Variables

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `NO_COLOR` | 禁用彩色输出 | 未设置 |
| `PLUGINFORGE_HOME` | 自定义配置目录 | `~/.pluginforge` |

---

## 🤝 贡献指南 | Contributing

我们欢迎并感谢所有形式的贡献！请阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 了解详情。

### 提交规范 | Commit Convention

遵循 Angular 提交规范：

```
feat: 新增功能
fix: 修复问题
docs: 文档更新
refactor: 代码重构
test: 测试相关
chore: 构建/工具链相关
```

### Issue 反馈 | Issue Reporting

提交 Issue 时请包含：
- PluginForge-CLI 版本
- Python 版本
- 操作系统
- 复现步骤
- 期望行为 vs 实际行为

---

## 📄 开源协议 | License

本项目基于 [MIT License](LICENSE) 开源。

---

<div align="center">

**PluginForge-CLI** · Built with ❤️ by the PluginForge Team

**Zero Dependencies · Pure Python · Cross-Platform**

</div>
