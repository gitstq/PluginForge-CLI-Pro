"""
CLI Command Handlers for PluginForge-CLI.
"""

import os
import sys
import json
import shutil
from datetime import datetime
from typing import Optional

from pluginforge.core.utils import (
    Colors, print_success, print_error, print_info, print_warning, print_step,
    print_banner, ensure_directory, write_json, read_json, read_file, write_file,
    get_config, init_config, update_config,
    validate_manifest, validate_plugin_directory, ValidationResult,
    register_plugin, unregister_plugin, list_registered_plugins,
    init_registry, get_registry,
    init_sandbox, create_sandbox_instance, cleanup_sandbox, list_sandboxes,
    test_plugin_entry, export_plugin_package,
    PLUGINFORGE_HOME, PLUGINFORGE_CONFIG, PLUGINFORGE_REGISTRY,
    PLUGINFORGE_MANIFEST_SCHEMA, CODEX_PLUGIN_MANIFEST_SCHEMA,
    MCP_SERVER_MANIFEST_SCHEMA, OPENAPI_MANIFEST_SCHEMA,
)
from pluginforge.core.scaffolder import create_plugin, list_templates, TEMPLATES


# ─── Help Command ─────────────────────────────────────────────────────────────

def cmd_help(args: list = None) -> None:
    """Show help information."""
    print_banner()
    help_text = """
Usage: pluginforge <command> [options]

Commands:
  create    Create a new plugin project from a template
  validate  Validate a plugin manifest and directory structure
  test      Test a plugin in an isolated sandbox
  register  Register a plugin in the local registry
  unregister  Unregister a plugin from the local registry
  list      List registered plugins
  templates List available project templates
  info      Show PluginForge configuration and environment info
  export    Export a plugin as a distributable package
  sandbox   Manage sandbox instances
  config    Manage PluginForge configuration
  version   Show version information
  help      Show this help message

Options:
  --format <format>   Specify plugin format (pluginforge, codex-plugin, mcp-server, openapi)
  --template <tmpl>  Specify project template
  --output <dir>      Output directory for new projects
  --force             Force operation without confirmation
  --json              Output in JSON format
  --quiet             Suppress non-error output
  --no-color          Disable colored output

Examples:
  pluginforge create my-plugin --template pluginforge-python
  pluginforge create my-mcp --template mcp-server-python
  pluginforge validate ./my-plugin
  pluginforge test ./my-plugin
  pluginforge register ./my-plugin
  pluginforge list
  pluginforge export ./my-plugin --output ./dist
  pluginforge info

Repository: https://github.com/gitstq/PluginForge-CLI
"""
    print(help_text)


# ─── Version Command ───────────────────────────────────────────────────────────

def cmd_version(args: list = None) -> None:
    """Show version information."""
    from pluginforge import __version__
    print(f"PluginForge-CLI v{__version__}")
    print(f"Python {sys.version.split()[0]}")
    print(f"Platform: {sys.platform}")


# ─── Create Command ───────────────────────────────────────────────────────────

def cmd_create(args: list) -> None:
    """Create a new plugin project."""
    if len(args) < 1:
        print_error("Usage: pluginforge create <plugin-name> [options]")
        print_info("Use 'pluginforge templates' to see available templates")
        return

    name = args[0]
    template = "pluginforge-python"
    output_dir = "."
    description = ""
    version = "0.1.0"
    author = ""
    tags = ""

    # Parse options
    i = 1
    while i < len(args):
        opt = args[i]
        if opt == "--template" and i + 1 < len(args):
            template = args[i + 1]
            i += 2
        elif opt == "--output" and i + 1 < len(args):
            output_dir = args[i + 1]
            i += 2
        elif opt == "--description" and i + 1 < len(args):
            description = args[i + 1]
            i += 2
        elif opt == "--version" and i + 1 < len(args):
            version = args[i + 1]
            i += 2
        elif opt == "--author" and i + 1 < len(args):
            author = args[i + 1]
            i += 2
        elif opt == "--tags" and i + 1 < len(args):
            tags = args[i + 1]
            i += 2
        else:
            i += 1

    print_banner()
    print_step(f"Creating plugin '{name}' with template '{template}'", 1, 3)
    success = create_plugin(
        name=name,
        output_dir=output_dir,
        template=template,
        description=description,
        version=version,
        author=author,
        tags=tags,
    )
    if success:
        print_success("Plugin creation complete!")


# ─── Validate Command ─────────────────────────────────────────────────────────

def cmd_validate(args: list) -> None:
    """Validate a plugin."""
    if len(args) < 1:
        print_error("Usage: pluginforge validate <plugin-directory>")
        return

    plugin_dir = args[0]
    json_output = "--json" in args

    print_step(f"Validating plugin at: {plugin_dir}", 1, 2)
    result = validate_plugin_directory(plugin_dir)

    if json_output:
        output = {
            "valid": result.is_valid,
            "errors": [{"path": e.path, "message": e.message} for e in result.errors],
            "warnings": [{"path": w.path, "message": w.message} for w in result.warnings],
            "infos": [{"path": i.path, "message": i.message} for i in result.infos],
        }
        print(json.dumps(output, indent=2))
    else:
        print()
        if result.is_valid:
            print_success(f"Validation passed! {result.summary()}")
        else:
            print_error(f"Validation failed! {result.summary()}")
        if result.total_issues > 0:
            print()
            print(result.detail_list())


# ─── Test Command ─────────────────────────────────────────────────────────────

def cmd_test(args: list) -> None:
    """Test a plugin in a sandbox."""
    if len(args) < 1:
        print_error("Usage: pluginforge test <plugin-directory>")
        return

    plugin_dir = args[0]
    json_output = "--json" in args
    cleanup = "--cleanup" in args

    print_step(f"Creating sandbox for: {plugin_dir}", 1, 4)

    # Create sandbox
    sandbox_path = create_sandbox_instance(plugin_dir)
    print_success(f"Sandbox created: {sandbox_path}")

    # Find and read manifest
    manifest_file = None
    for fname in ["plugin.json", "mcp.json", "openapi.json"]:
        candidate = os.path.join(sandbox_path, fname)
        if os.path.exists(candidate):
            manifest_file = candidate
            break

    if manifest_file is None:
        print_error("No manifest file found in plugin directory")
        if cleanup:
            cleanup_sandbox(sandbox_path)
        return

    manifest = read_json(manifest_file)
    if manifest is None:
        print_error(f"Failed to parse manifest: {manifest_file}")
        if cleanup:
            cleanup_sandbox(sandbox_path)
        return

    # Validate
    print_step("Validating manifest...", 2, 4)
    validation = validate_plugin_directory(sandbox_path)
    if validation.is_valid:
        print_success(f"Manifest valid: {validation.summary()}")
    else:
        print_error(f"Manifest issues: {validation.summary()}")
        print(validation.detail_list())

    # Test entry point
    print_step("Testing entry point...", 3, 4)
    test_result = test_plugin_entry(sandbox_path, manifest)
    if test_result["exists"] and test_result["syntax_ok"]:
        print_success(f"Entry point OK: {test_result['entry']}")
    elif test_result["errors"]:
        for err in test_result["errors"]:
            print_error(err)
    else:
        print_warning(f"Entry point: {test_result['entry']} (basic check passed)")

    # Summary
    print_step("Test complete!", 4, 4)
    if json_output:
        print(json.dumps({
            "sandbox_path": sandbox_path,
            "manifest": manifest_file,
            "validation": {
                "valid": validation.is_valid,
                "errors": len(validation.errors),
                "warnings": len(validation.warnings),
            },
            "entry_test": test_result,
        }, indent=2))
    else:
        print_info(f"Sandbox path: {sandbox_path}")
        if not cleanup:
            print_info("Sandbox preserved. Use 'pluginforge sandbox list' to view, 'pluginforge sandbox cleanup <name>' to remove.")

    if cleanup:
        cleanup_sandbox(sandbox_path)
        print_info("Sandbox cleaned up.")


# ─── Register Command ──────────────────────────────────────────────────────────

def cmd_register(args: list) -> None:
    """Register a plugin."""
    if len(args) < 1:
        print_error("Usage: pluginforge register <plugin-directory>")
        return

    plugin_dir = args[0]

    # Find manifest
    manifest_file = None
    for fname in ["plugin.json", "mcp.json", "openapi.json"]:
        candidate = os.path.join(plugin_dir, fname)
        if os.path.exists(candidate):
            manifest_file = candidate
            break

    if manifest_file is None:
        print_error("No manifest file found")
        return

    manifest = read_json(manifest_file)
    if manifest is None:
        print_error(f"Failed to parse manifest: {manifest_file}")
        return

    # Validate first
    validation = validate_plugin_directory(plugin_dir)
    if not validation.is_valid:
        print_error("Plugin validation failed. Fix errors before registering.")
        print(validation.detail_list())
        return

    # Register
    success = register_plugin(plugin_dir, manifest)
    if success:
        print_success(f"Plugin '{manifest.get('name')}' registered successfully!")
    else:
        print_error("Failed to register plugin")


# ─── Unregister Command ────────────────────────────────────────────────────────

def cmd_unregister(args: list) -> None:
    """Unregister a plugin."""
    if len(args) < 1:
        print_error("Usage: pluginforge unregister <plugin-name>")
        return

    plugin_name = args[0]
    success = unregister_plugin(plugin_name)
    if success:
        print_success(f"Plugin '{plugin_name}' unregistered successfully!")
    else:
        print_error(f"Plugin '{plugin_name}' not found in registry")


# ─── List Command ────────────────────────────────────────────────────────────

def cmd_list(args: list) -> None:
    """List registered plugins."""
    json_output = "--json" in args
    plugins = list_registered_plugins()

    if json_output:
        print(json.dumps(plugins, indent=2))
        return

    if not plugins:
        print_info("No plugins registered. Use 'pluginforge register <dir>' to register.")
        return

    print_banner()
    print(Colors.style(f"  Registered Plugins ({len(plugins)})", "bold", "white"))
    print(Colors.style("  " + "─" * 60, "dim"))
    for p in plugins:
        name = Colors.style(p["name"], "cyan", "bold")
        version = Colors.style(f"v{p['version']}", "dim")
        fmt = Colors.style(f"[{p.get('format', 'unknown')}]", "yellow")
        desc = p.get("description", "")[:50]
        print(f"  {name} {version} {fmt}")
        print(f"    {desc}")
        path_str = f'Path: {p["path"]}'
        print(f"    {Colors.style(path_str, 'dim')}")
        print()


# ─── Templates Command ───────────────────────────────────────────────────────

def cmd_templates(args: list) -> None:
    """List available templates."""
    json_output = "--json" in args
    templates = list_templates()

    if json_output:
        print(json.dumps(templates, indent=2))
        return

    print_banner()
    print(Colors.style("  Available Templates", "bold", "white"))
    print(Colors.style("  " + "─" * 60, "dim"))
    for t in templates:
        key = Colors.style(f"  {t['key']}", "cyan", "bold")
        fmt = Colors.style(f"[{t['format']}]", "yellow")
        runtime = Colors.style(f"({t['runtime']})", "dim")
        print(f"{key} {fmt} {runtime}")
        print(f"    {t['description']}")
        print()


# ─── Info Command ─────────────────────────────────────────────────────────────

def cmd_info(args: list) -> None:
    """Show PluginForge environment info."""
    json_output = "--json" in args
    config = get_config()
    registry = get_registry()

    if json_output:
        print(json.dumps({
            "config": config,
            "registry_stats": {
                "total_plugins": len(registry.get("plugins", [])),
                "registry_path": PLUGINFORGE_REGISTRY,
            },
            "environment": {
                "home": PLUGINFORGE_HOME,
                "python_version": sys.version,
                "platform": sys.platform,
            },
        }, indent=2, default=str))
        return

    print_banner()
    print(Colors.style("  Environment Information", "bold", "white"))
    print(Colors.style("  " + "─" * 60, "dim"))
    print(f"  PluginForge Home:    {PLUGINFORGE_HOME}")
    print(f"  Config File:         {PLUGINFORGE_CONFIG}")
    print(f"  Registry File:       {PLUGINFORGE_REGISTRY}")
    print(f"  Sandbox Dir:         {os.path.join(PLUGINFORGE_HOME, 'sandbox')}")
    print(f"  Python Version:      {sys.version.split()[0]}")
    print(f"  Platform:           {sys.platform}")
    print()
    print(Colors.style("  Configuration", "bold", "white"))
    print(Colors.style("  " + "─" * 60, "dim"))
    print(f"  Default Format:      {config.get('default_format', 'pluginforge')}")
    print(f"  Supported Formats:   {', '.join(config.get('supported_formats', []))}")
    print(f"  LLM Backends:       {', '.join(config.get('llm_backends', []))}")
    print()
    print(Colors.style("  Registry Stats", "bold", "white"))
    print(Colors.style("  " + "─" * 60, "dim"))
    plugins = registry.get("plugins", [])
    print(f"  Registered Plugins:  {len(plugins)}")
    if plugins:
        for p in plugins:
            print(f"    - {p['name']} v{p['version']} ({p.get('format', 'unknown')})")


# ─── Export Command ────────────────────────────────────────────────────────────

def cmd_export(args: list) -> None:
    """Export a plugin as a distributable package."""
    if len(args) < 1:
        print_error("Usage: pluginforge export <plugin-directory> [--output <dir>] [--format zip]")
        return

    plugin_dir = args[0]
    output_dir = "./dist"
    fmt = "zip"

    i = 1
    while i < len(args):
        opt = args[i]
        if opt == "--output" and i + 1 < len(args):
            output_dir = args[i + 1]
            i += 2
        elif opt == "--format" and i + 1 < len(args):
            fmt = args[i + 1]
            i += 2
        else:
            i += 1

    print_step(f"Exporting plugin from: {plugin_dir}", 1, 2)
    result = export_plugin_package(plugin_dir, output_dir, fmt)
    if result:
        print_success(f"Plugin exported to: {result}")
    else:
        print_error("Export failed")


# ─── Sandbox Command ──────────────────────────────────────────────────────────

def cmd_sandbox(args: list) -> None:
    """Manage sandbox instances."""
    if len(args) < 1:
        print_error("Usage: pluginforge sandbox <list|cleanup <name>|cleanup-all>")
        return

    subcmd = args[0]

    if subcmd == "list":
        sandboxes = list_sandboxes()
        if not sandboxes:
            print_info("No sandbox instances found.")
            return
        print(Colors.style("  Sandbox Instances", "bold", "white"))
        print(Colors.style("  " + "─" * 60, "dim"))
        for s in sandboxes:
            print(f"  {Colors.style(s['name'], 'cyan', 'bold')}")
            print(f"    Path: {s['path']}")
            print(f"    Created: {s['created_at']}")
            print()

    elif subcmd == "cleanup" and len(args) > 1:
        name = args[1]
        sandbox_base = init_sandbox()
        path = os.path.join(sandbox_base, name)
        if cleanup_sandbox(path):
            print_success(f"Sandbox '{name}' cleaned up.")
        else:
            print_error(f"Sandbox '{name}' not found or cannot be removed.")

    elif subcmd == "cleanup-all":
        sandbox_base = init_sandbox()
        if os.path.exists(sandbox_base):
            count = 0
            for name in os.listdir(sandbox_base):
                path = os.path.join(sandbox_base, name)
                if os.path.isdir(path):
                    cleanup_sandbox(path)
                    count += 1
            print_success(f"Cleaned up {count} sandbox instance(s).")
        else:
            print_info("No sandbox directory found.")

    else:
        print_error(f"Unknown sandbox subcommand: {subcmd}")
        print_info("Available: list, cleanup <name>, cleanup-all")


# ─── Config Command ───────────────────────────────────────────────────────────

def cmd_config(args: list) -> None:
    """Manage PluginForge configuration."""
    if len(args) < 1:
        config = get_config()
        print(Colors.style("  Current Configuration", "bold", "white"))
        print(Colors.style("  " + "─" * 60, "dim"))
        for key, val in config.items():
            if isinstance(val, (list, dict)):
                val = json.dumps(val, indent=2)
            print(f"  {Colors.style(key, 'cyan')}: {val}")
        return

    subcmd = args[0]

    if subcmd == "set" and len(args) >= 3:
        key = args[1]
        value = args[2]
        # Try to parse as JSON
        try:
            value = json.loads(value)
        except (json.JSONDecodeError, ValueError):
            pass
        update_config({key: value})
        print_success(f"Config updated: {key} = {value}")

    elif subcmd == "reset":
        if os.path.exists(PLUGINFORGE_CONFIG):
            os.remove(PLUGINFORGE_CONFIG)
        init_config()
        print_success("Configuration reset to defaults.")

    elif subcmd == "init":
        init_config()
        init_registry()
        print_success("PluginForge environment initialized.")

    else:
        print_error(f"Unknown config subcommand: {subcmd}")
        print_info("Available: set <key> <value>, reset, init")


# ─── Command Router ──────────────────────────────────────────────────────────

COMMAND_MAP = {
    "help": cmd_help,
    "version": cmd_version,
    "create": cmd_create,
    "validate": cmd_validate,
    "test": cmd_test,
    "register": cmd_register,
    "unregister": cmd_unregister,
    "list": cmd_list,
    "ls": cmd_list,
    "templates": cmd_templates,
    "template": cmd_templates,
    "info": cmd_info,
    "export": cmd_export,
    "sandbox": cmd_sandbox,
    "config": cmd_config,
}

def main(args: list = None) -> None:
    """Main entry point for PluginForge-CLI."""
    if args is None:
        args = sys.argv[1:]

    if len(args) == 0 or args[0] in ("help", "--help", "-h"):
        cmd_help(args)
        return

    if args[0] in ("version", "--version", "-v"):
        cmd_version(args)
        return

    cmd = args[0]
    handler = COMMAND_MAP.get(cmd)
    if handler:
        handler(args[1:])
    else:
        print_error(f"Unknown command: {cmd}")
        print_info("Use 'pluginforge help' to see available commands")
        sys.exit(1)
