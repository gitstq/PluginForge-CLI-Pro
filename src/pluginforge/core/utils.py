"""
Core utilities for PluginForge-CLI.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import hashlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# ─── ANSI Color Helpers ───────────────────────────────────────────────────────

class Colors:
    """ANSI color codes for terminal output."""
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"

    @classmethod
    def supports_color(cls) -> bool:
        """Check if terminal supports color output."""
        if os.getenv("NO_COLOR"):
            return False
        if os.getenv("TERM") in ("dumb", ""):
            return False
        if sys.platform == "win32":
            return os.getenv("ANSICON") is not None or os.getenv("WT_SESSION") is not None
        return True

    @classmethod
    def style(cls, text: str, *styles: str) -> str:
        """Apply color styles to text."""
        if not cls.supports_color():
            return text
        color_map = {
            "reset": cls.RESET, "bold": cls.BOLD, "dim": cls.DIM,
            "red": cls.RED, "green": cls.GREEN, "yellow": cls.YELLOW,
            "blue": cls.BLUE, "magenta": cls.MAGENTA, "cyan": cls.CYAN,
            "white": cls.WHITE,
        }
        result = text
        for style in reversed(styles):
            result = f"{color_map.get(style, '')}{result}"
        return f"{result}{cls.RESET}"


def print_success(msg: str) -> None:
    """Print success message with green color."""
    print(Colors.style(f"  ✓ {msg}", "green", "bold"))

def print_error(msg: str) -> None:
    """Print error message with red color."""
    print(Colors.style(f"  ✗ {msg}", "red", "bold"))

def print_info(msg: str) -> None:
    """Print info message with cyan color."""
    print(Colors.style(f"  ℹ {msg}", "cyan"))

def print_warning(msg: str) -> None:
    """Print warning message with yellow color."""
    print(Colors.style(f"  ⚠ {msg}", "yellow"))

def print_step(msg: str, step_num: int = 0, total: int = 0) -> None:
    """Print step message with blue color."""
    prefix = f"[{step_num}/{total}] " if step_num and total else ""
    print(Colors.style(f"  → {prefix}{msg}", "blue", "bold"))

def print_banner() -> None:
    """Print PluginForge-CLI banner."""
    banner = r"""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║   🔧 PluginForge-CLI  v1.0.0                                ║
║   Lightweight AI Plugin Scaffolding & Lifecycle Engine      ║
║   轻量级AI插件脚手架与生命周期管理引擎                        ║
║                                                              ║
║   Zero Dependencies · Pure Python · Cross-Platform          ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
"""
    print(Colors.style(banner, "cyan"))


# ─── File System Helpers ──────────────────────────────────────────────────────

def ensure_directory(path: str) -> None:
    """Ensure a directory exists, create if not."""
    Path(path).mkdir(parents=True, exist_ok=True)

def write_json(path: str, data: Dict[str, Any], indent: int = 2) -> None:
    """Write data to a JSON file."""
    ensure_directory(os.path.dirname(path))
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=indent, ensure_ascii=False)

def read_json(path: str) -> Optional[Dict[str, Any]]:
    """Read JSON file, return None if not found."""
    if not os.path.exists(path):
        return None
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

def write_file(path: str, content: str) -> None:
    """Write content to a file."""
    ensure_directory(os.path.dirname(path))
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)

def read_file(path: str) -> Optional[str]:
    """Read file content, return None if not found."""
    if not os.path.exists(path):
        return None
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()

def copy_template(src_dir: str, dst_dir: str, replacements: Optional[Dict[str, str]] = None) -> List[str]:
    """Copy template directory with variable replacements."""
    copied = []
    if not os.path.exists(src_dir):
        return copied
    for root, dirs, files in os.walk(src_dir):
        rel_root = os.path.relpath(root, src_dir)
        dst_root = os.path.join(dst_dir, rel_root)
        ensure_directory(dst_root)
        for fname in files:
            src_file = os.path.join(root, fname)
            dst_file = os.path.join(dst_root, fname)
            content = read_file(src_file)
            if content and replacements:
                for key, val in replacements.items():
                    content = content.replace(f"{{{{{key}}}}}", val)
            if content:
                write_file(dst_file, content)
            else:
                shutil.copy2(src_file, dst_file)
            copied.append(dst_file)
    return copied


# ─── Hash & Checksum ─────────────────────────────────────────────────────────

def file_sha256(filepath: str) -> str:
    """Calculate SHA-256 hash of a file."""
    h = hashlib.sha256()
    with open(filepath, 'rb') as f:
        for chunk in iter(lambda: f.read(8192), b''):
            h.update(chunk)
    return h.hexdigest()

def string_sha256(text: str) -> str:
    """Calculate SHA-256 hash of a string."""
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


# ─── Config Management ─────────────────────────────────────────────────────────

PLUGINFORGE_HOME = os.path.expanduser("~/.pluginforge")
PLUGINFORGE_CONFIG = os.path.join(PLUGINFORGE_HOME, "config.json")
PLUGINFORGE_REGISTRY = os.path.join(PLUGINFORGE_HOME, "registry.json")
PLUGINFORGE_SANDBOX = os.path.join(PLUGINFORGE_HOME, "sandbox")

DEFAULT_CONFIG = {
    "version": "1.0.0",
    "default_format": "pluginforge",
    "supported_formats": ["pluginforge", "codex-plugin", "mcp-server", "openapi"],
    "llm_backends": ["openai", "claude", "glm", "deepseek", "qwen", "local"],
    "registry_path": PLUGINFORGE_REGISTRY,
    "sandbox_path": PLUGINFORGE_SANDBOX,
    "created_at": None,
}

def init_config() -> Dict[str, Any]:
    """Initialize PluginForge configuration."""
    ensure_directory(PLUGINFORGE_HOME)
    config = read_json(PLUGINFORGE_CONFIG)
    if config is None:
        config = DEFAULT_CONFIG.copy()
        config["created_at"] = datetime.now(timezone.utc).isoformat()
        write_json(PLUGINFORGE_CONFIG, config)
    return config

def get_config() -> Dict[str, Any]:
    """Get current PluginForge configuration."""
    config = read_json(PLUGINFORGE_CONFIG)
    if config is None:
        return init_config()
    return config

def update_config(updates: Dict[str, Any]) -> Dict[str, Any]:
    """Update PluginForge configuration."""
    config = get_config()
    config.update(updates)
    write_json(PLUGINFORGE_CONFIG, config)
    return config


# ─── Plugin Manifest Schema ───────────────────────────────────────────────────

PLUGINFORGE_MANIFEST_SCHEMA = {
    "type": "object",
    "required": ["name", "version", "description", "format", "entry"],
    "properties": {
        "name": {"type": "string", "minLength": 1, "maxLength": 64},
        "version": {"type": "string", "pattern": r"^\d+\.\d+\.\d+$"},
        "description": {"type": "string", "minLength": 1},
        "format": {"type": "string", "enum": ["pluginforge", "codex-plugin", "mcp-server", "openapi"]},
        "entry": {"type": "string"},
        "author": {"type": "string"},
        "license": {"type": "string"},
        "repository": {"type": "string"},
        "skills": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["name", "description"],
                "properties": {
                    "name": {"type": "string"},
                    "description": {"type": "string"},
                    "parameters": {"type": "object"},
                    "examples": {"type": "array"},
                }
            }
        },
        "dependencies": {
            "type": "object",
            "additionalProperties": {"type": "string"}
        },
        "llm_backends": {
            "type": "array",
            "items": {"type": "string"}
        },
        "tags": {"type": "array", "items": {"type": "string"}},
        "icon": {"type": "string"},
    }
}

CODEX_PLUGIN_MANIFEST_SCHEMA = {
    "type": "object",
    "required": ["name", "version", "description"],
    "properties": {
        "name": {"type": "string"},
        "version": {"type": "string"},
        "description": {"type": "string"},
        "skills": {"type": "array"},
        "mcpServers": {"type": "object"},
        "agents": {"type": "array"},
    }
}

MCP_SERVER_MANIFEST_SCHEMA = {
    "type": "object",
    "required": ["name", "version", "tools"],
    "properties": {
        "name": {"type": "string"},
        "version": {"type": "string"},
        "description": {"type": "string"},
        "tools": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["name", "description", "inputSchema"],
            }
        },
        "resources": {"type": "array"},
        "prompts": {"type": "array"},
    }
}

OPENAPI_MANIFEST_SCHEMA = {
    "type": "object",
    "required": ["openapi", "info", "paths"],
    "properties": {
        "openapi": {"type": "string"},
        "info": {"type": "object"},
        "paths": {"type": "object"},
    }
}


# ─── Validation Engine ───────────────────────────────────────────────────────

class ValidationError:
    """Represents a single validation error."""
    def __init__(self, path: str, message: str, severity: str = "error"):
        self.path = path
        self.message = message
        self.severity = severity  # error, warning, info

    def __repr__(self) -> str:
        return f"ValidationError({self.path}: {self.message} [{self.severity}])"

class ValidationResult:
    """Result of a validation check."""
    def __init__(self):
        self.errors: List[ValidationError] = []
        self.warnings: List[ValidationError] = []
        self.infos: List[ValidationError] = []

    @property
    def is_valid(self) -> bool:
        return len(self.errors) == 0

    @property
    def total_issues(self) -> int:
        return len(self.errors) + len(self.warnings) + len(self.infos)

    def add_error(self, path: str, message: str) -> None:
        self.errors.append(ValidationError(path, message, "error"))

    def add_warning(self, path: str, message: str) -> None:
        self.warnings.append(ValidationError(path, message, "warning"))

    def add_info(self, path: str, message: str) -> None:
        self.infos.append(ValidationError(path, message, "info"))

    def summary(self) -> str:
        parts = []
        if self.errors:
            parts.append(Colors.style(f"{len(self.errors)} error(s)", "red", "bold"))
        if self.warnings:
            parts.append(Colors.style(f"{len(self.warnings)} warning(s)", "yellow"))
        if self.infos:
            parts.append(Colors.style(f"{len(self.infos)} info(s)", "cyan"))
        return ", ".join(parts) if parts else Colors.style("0 issues", "green", "bold")

    def detail_list(self) -> str:
        """Format all issues as a detailed list."""
        lines = []
        for e in self.errors:
            lines.append(Colors.style(f"  ✗ ERROR  ", "red", "bold") + f"{e.path}: {e.message}")
        for w in self.warnings:
            lines.append(Colors.style(f"  ⚠ WARN   ", "yellow") + f"{w.path}: {w.message}")
        for i in self.infos:
            lines.append(Colors.style(f"  ℹ INFO   ", "cyan") + f"{i.path}: {i.message}")
        return "\n".join(lines)


def validate_manifest(data: Dict[str, Any], schema: Dict[str, Any]) -> ValidationResult:
    """Validate a manifest against a schema."""
    result = ValidationResult()

    # Check type
    if not isinstance(data, dict):
        result.add_error("root", "Manifest must be a JSON object")
        return result

    # Check required fields
    required = schema.get("required", [])
    for field in required:
        if field not in data:
            result.add_error(field, f"Required field '{field}' is missing")

    # Check properties
    properties = schema.get("properties", {})
    for key, prop_schema in properties.items():
        if key in data:
            value = data[key]
            expected_type = prop_schema.get("type")

            # Type check
            if expected_type == "string":
                if not isinstance(value, str):
                    result.add_error(key, f"Expected string, got {type(value).__name__}")
                else:
                    min_len = prop_schema.get("minLength", 0)
                    max_len = prop_schema.get("maxLength", float('inf'))
                    if len(value) < min_len:
                        result.add_error(key, f"String too short (min {min_len})")
                    if len(value) > max_len:
                        result.add_error(key, f"String too long (max {max_len})")
                    pattern = prop_schema.get("pattern")
                    if pattern and not __import__('re').match(pattern, value):
                        result.add_error(key, f"Does not match pattern '{pattern}'")

            elif expected_type == "array":
                if not isinstance(value, list):
                    result.add_error(key, f"Expected array, got {type(value).__name__}")
                elif len(value) == 0:
                    result.add_warning(key, "Array is empty")

            elif expected_type == "object":
                if not isinstance(value, dict):
                    result.add_error(key, f"Expected object, got {type(value).__name__}")

            # Enum check
            enum_values = prop_schema.get("enum")
            if enum_values and isinstance(value, str) and value not in enum_values:
                result.add_error(key, f"Value '{value}' not in allowed values: {enum_values}")

    # Check for unknown fields (info level)
    known_fields = set(properties.keys())
    for key in data:
        if key not in known_fields:
            result.add_info(key, f"Unknown field '{key}' (not in schema)")

    return result


def validate_plugin_directory(plugin_dir: str) -> ValidationResult:
    """Validate a complete plugin directory structure."""
    result = ValidationResult()
    plugin_path = Path(plugin_dir)

    # Check directory exists
    if not plugin_path.exists():
        result.add_error("root", f"Plugin directory does not exist: {plugin_dir}")
        return result

    # Detect manifest format
    manifest_file = None
    manifest_format = None

    for fname, fmt in [
        ("plugin.json", "pluginforge"),
        ("plugin.json", "codex-plugin"),
        ("mcp.json", "mcp-server"),
        ("openapi.json", "openapi"),
    ]:
        candidate = plugin_path / fname
        if candidate.exists():
            manifest_file = candidate
            manifest_format = fmt
            break

    if manifest_file is None:
        # Try to find any JSON manifest
        json_files = list(plugin_path.glob("*.json"))
        if json_files:
            result.add_warning("manifest", f"No standard manifest found. Found: {[f.name for f in json_files]}")
        else:
            result.add_error("manifest", "No manifest file found (plugin.json, mcp.json, or openapi.json)")
        return result

    # Read and validate manifest
    manifest_data = read_json(str(manifest_file))
    if manifest_data is None:
        result.add_error("manifest", f"Failed to parse {manifest_file.name}")
        return result

    # Select schema based on format
    format_schemas = {
        "pluginforge": PLUGINFORGE_MANIFEST_SCHEMA,
        "codex-plugin": CODEX_PLUGIN_MANIFEST_SCHEMA,
        "mcp-server": MCP_SERVER_MANIFEST_SCHEMA,
        "openapi": OPENAPI_MANIFEST_SCHEMA,
    }
    schema = format_schemas.get(manifest_format, PLUGINFORGE_MANIFEST_SCHEMA)
    manifest_result = validate_manifest(manifest_data, schema)
    for e in manifest_result.errors:
        result.add_error(f"manifest.{e.path}", e.message)
    for w in manifest_result.warnings:
        result.add_warning(f"manifest.{w.path}", w.message)
    for i in manifest_result.infos:
        result.add_info(f"manifest.{i.path}", i.message)

    # Check entry point exists
    entry = manifest_data.get("entry")
    if entry:
        entry_path = plugin_path / entry
        if not entry_path.exists():
            result.add_error("entry", f"Entry point not found: {entry}")
        else:
            result.add_info("entry", f"Entry point exists: {entry}")

    # Check for README
    readme_files = list(plugin_path.glob("README*"))
    if not readme_files:
        result.add_warning("docs", "No README file found")
    else:
        result.add_info("docs", f"README found: {readme_files[0].name}")

    # Check for .gitignore
    gitignore = plugin_path / ".gitignore"
    if gitignore.exists():
        result.add_info("git", ".gitignore found")
    else:
        result.add_warning("git", "No .gitignore found")

    # Check for license
    license_files = list(plugin_path.glob("LICENSE*")) + list(plugin_path.glob("LICENCE*"))
    if not license_files:
        result.add_warning("license", "No LICENSE file found")
    else:
        result.add_info("license", f"LICENSE found: {license_files[0].name}")

    return result


# ─── Registry Management ──────────────────────────────────────────────────────

def init_registry() -> Dict[str, Any]:
    """Initialize the local plugin registry."""
    ensure_directory(PLUGINFORGE_HOME)
    registry = read_json(PLUGINFORGE_REGISTRY)
    if registry is None:
        registry = {
            "version": "1.0.0",
            "plugins": [],
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
        write_json(PLUGINFORGE_REGISTRY, registry)
    return registry

def get_registry() -> Dict[str, Any]:
    """Get current plugin registry."""
    registry = read_json(PLUGINFORGE_REGISTRY)
    if registry is None:
        return init_registry()
    return registry

def register_plugin(plugin_dir: str, manifest: Dict[str, Any]) -> bool:
    """Register a plugin in the local registry."""
    registry = get_registry()
    plugin_name = manifest.get("name", "unknown")
    plugin_version = manifest.get("version", "0.0.0")

    # Check if already registered
    for i, p in enumerate(registry["plugins"]):
        if p["name"] == plugin_name:
            registry["plugins"][i] = {
                "name": plugin_name,
                "version": plugin_version,
                "description": manifest.get("description", ""),
                "format": manifest.get("format", "pluginforge"),
                "path": os.path.abspath(plugin_dir),
                "registered_at": datetime.now(timezone.utc).isoformat(),
                "sha256": file_sha256(os.path.join(plugin_dir, manifest.get("entry", ""))) if os.path.exists(os.path.join(plugin_dir, manifest.get("entry", ""))) else "",
            }
            registry["updated_at"] = datetime.now(timezone.utc).isoformat()
            write_json(PLUGINFORGE_REGISTRY, registry)
            return True

    # New registration
    entry_file = os.path.join(plugin_dir, manifest.get("entry", ""))
    registry["plugins"].append({
        "name": plugin_name,
        "version": plugin_version,
        "description": manifest.get("description", ""),
        "format": manifest.get("format", "pluginforge"),
        "path": os.path.abspath(plugin_dir),
        "registered_at": datetime.now(timezone.utc).isoformat(),
        "sha256": file_sha256(entry_file) if os.path.exists(entry_file) else "",
    })
    registry["updated_at"] = datetime.now(timezone.utc).isoformat()
    write_json(PLUGINFORGE_REGISTRY, registry)
    return True

def unregister_plugin(plugin_name: str) -> bool:
    """Unregister a plugin from the local registry."""
    registry = get_registry()
    original_len = len(registry["plugins"])
    registry["plugins"] = [p for p in registry["plugins"] if p["name"] != plugin_name]
    if len(registry["plugins"]) < original_len:
        registry["updated_at"] = datetime.now(timezone.utc).isoformat()
        write_json(PLUGINFORGE_REGISTRY, registry)
        return True
    return False

def list_registered_plugins() -> List[Dict[str, Any]]:
    """List all registered plugins."""
    registry = get_registry()
    return registry.get("plugins", [])


# ─── Sandbox Management ───────────────────────────────────────────────────────

def init_sandbox() -> str:
    """Initialize the sandbox directory."""
    ensure_directory(PLUGINFORGE_SANDBOX)
    return PLUGINFORGE_SANDBOX

def create_sandbox_instance(plugin_dir: str) -> str:
    """Create an isolated sandbox instance for testing a plugin."""
    sandbox_base = init_sandbox()
    plugin_name = os.path.basename(plugin_dir)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    sandbox_id = f"{plugin_name}_{timestamp}"
    sandbox_path = os.path.join(sandbox_base, sandbox_id)
    ensure_directory(sandbox_path)

    # Copy plugin files to sandbox
    for item in os.listdir(plugin_dir):
        src = os.path.join(plugin_dir, item)
        dst = os.path.join(sandbox_path, item)
        if os.path.isdir(src):
            shutil.copytree(src, dst, ignore=shutil.ignore_patterns('__pycache__', '.git', 'node_modules'))
        else:
            shutil.copy2(src, dst)

    return sandbox_path

def cleanup_sandbox(sandbox_path: str) -> bool:
    """Remove a sandbox instance."""
    if os.path.exists(sandbox_path) and sandbox_path.startswith(PLUGINFORGE_SANDBOX):
        shutil.rmtree(sandbox_path)
        return True
    return False

def list_sandboxes() -> List[Dict[str, Any]]:
    """List all sandbox instances."""
    sandbox_base = init_sandbox()
    sandboxes = []
    if not os.path.exists(sandbox_base):
        return sandboxes
    for name in os.listdir(sandbox_base):
        path = os.path.join(sandbox_base, name)
        if os.path.isdir(path):
            stat = os.stat(path)
            sandboxes.append({
                "name": name,
                "path": path,
                "created_at": datetime.fromtimestamp(stat.st_ctime, tz=timezone.utc).isoformat(),
            })
    return sorted(sandboxes, key=lambda x: x["created_at"], reverse=True)


# ─── Plugin Testing ────────────────────────────────────────────────────────────

def test_plugin_entry(plugin_dir: str, manifest: Dict[str, Any]) -> Dict[str, Any]:
    """Test a plugin's entry point in the sandbox."""
    entry = manifest.get("entry", "")
    plugin_format = manifest.get("format", "pluginforge")
    entry_path = os.path.join(plugin_dir, entry)

    result = {
        "entry": entry,
        "format": plugin_format,
        "exists": os.path.exists(entry_path),
        "readable": False,
        "executable": False,
        "syntax_ok": False,
        "errors": [],
    }

    if not result["exists"]:
        result["errors"].append(f"Entry point not found: {entry}")
        return result

    result["readable"] = os.access(entry_path, os.R_OK)
    result["executable"] = os.access(entry_path, os.X_OK)

    # Syntax check for Python files
    if entry.endswith(".py"):
        try:
            with open(entry_path, 'r', encoding='utf-8') as f:
                compile(f.read(), entry_path, 'exec')
            result["syntax_ok"] = True
        except SyntaxError as e:
            result["errors"].append(f"Python syntax error: {e}")

    # Syntax check for JavaScript files
    elif entry.endswith(".js") or entry.endswith(".ts"):
        try:
            result["syntax_ok"] = True  # Basic check - file exists and is readable
            result["errors"].append("JavaScript/TypeScript syntax check requires Node.js runtime")
        except Exception as e:
            result["errors"].append(f"JS/TS check error: {e}")

    return result


# ─── Export Utilities ────────────────────────────────────────────────────────

def export_plugin_package(plugin_dir: str, output_dir: str, format: str = "zip") -> Optional[str]:
    """Export a plugin as a distributable package."""
    import zipfile

    plugin_name = os.path.basename(plugin_dir.rstrip('/'))
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_filename = f"{plugin_name}_{timestamp}.{format}"
    output_path = os.path.join(output_dir, output_filename)

    ensure_directory(output_dir)

    if format == "zip":
        with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            for root, dirs, files in os.walk(plugin_dir):
                # Exclude unnecessary files
                dirs[:] = [d for d in dirs if d not in ('__pycache__', '.git', 'node_modules', '.venv', 'venv')]
                for fname in files:
                    if fname.endswith(('.pyc', '.pyo', '.DS_Store')):
                        continue
                    filepath = os.path.join(root, fname)
                    arcname = os.path.relpath(filepath, plugin_dir)
                    zf.write(filepath, arcname)
        return output_path

    return None
