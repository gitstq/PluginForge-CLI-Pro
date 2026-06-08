"""
PluginForge-CLI Entry Point
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from pluginforge.__main__ import main

if __name__ == '__main__':
    main()
