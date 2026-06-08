#!/usr/bin/env python3
"""
PluginForge-CLI - Lightweight AI Plugin Scaffolding & Lifecycle Management Engine
轻量级AI插件脚手架与生命周期管理CLI引擎

Zero external dependencies, pure Python standard library.
"""

import sys
import os

# Add src to path for development
src_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')
if os.path.exists(src_path):
    sys.path.insert(0, src_path)

from pluginforge.commands.cli import main

if __name__ == '__main__':
    main()
