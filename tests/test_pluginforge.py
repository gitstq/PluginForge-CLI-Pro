"""
Unit tests for PluginForge-CLI.
"""

import json
import os
import sys
import tempfile
import shutil
import unittest

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from pluginforge.core.utils import (
    Colors, validate_manifest, validate_plugin_directory,
    ValidationResult, ValidationError,
    file_sha256, string_sha256,
    init_config, get_config, update_config,
    init_registry, get_registry,
    register_plugin, unregister_plugin, list_registered_plugins,
    PLUGINFORGE_HOME, PLUGINFORGE_MANIFEST_SCHEMA,
)
from pluginforge.core.scaffolder import (
    create_plugin, list_templates, TEMPLATES,
)
from pluginforge.commands.cli import (
    cmd_version, cmd_templates, cmd_info,
)


class TestColors(unittest.TestCase):
    """Test ANSI color utilities."""

    def test_style(self):
        """Test color styling."""
        # Ensure color support for test
        original = os.environ.get("TERM")
        os.environ["TERM"] = "xterm-256color"
        try:
            result = Colors.style("test", "red", "bold")
            # If terminal supports color, check for ANSI codes
            # Otherwise, just check text is present
            self.assertIn("test", result)
        finally:
            if original is None:
                os.environ.pop("TERM", None)
            else:
                os.environ["TERM"] = original

    def test_no_color(self):
        """Test no-color mode."""
        original = os.environ.get("NO_COLOR")
        try:
            os.environ["NO_COLOR"] = "1"
            result = Colors.style("test", "red", "bold")
            self.assertEqual(result, "test")
        finally:
            if original is None:
                os.environ.pop("NO_COLOR", None)
            else:
                os.environ["NO_COLOR"] = original


class TestValidation(unittest.TestCase):
    """Test manifest validation."""

    def test_valid_pluginforge_manifest(self):
        """Test valid PluginForge manifest."""
        manifest = {
            "name": "test-plugin",
            "version": "1.0.0",
            "description": "A test plugin",
            "format": "pluginforge",
            "entry": "main.py",
        }
        result = validate_manifest(manifest, PLUGINFORGE_MANIFEST_SCHEMA)
        self.assertTrue(result.is_valid)

    def test_missing_required_field(self):
        """Test missing required field."""
        manifest = {
            "name": "test-plugin",
            "version": "1.0.0",
        }
        result = validate_manifest(manifest, PLUGINFORGE_MANIFEST_SCHEMA)
        self.assertFalse(result.is_valid)
        self.assertTrue(any(e.path == "description" for e in result.errors))

    def test_invalid_version_format(self):
        """Test invalid version format."""
        manifest = {
            "name": "test-plugin",
            "version": "not-a-version",
            "description": "A test plugin",
            "format": "pluginforge",
            "entry": "main.py",
        }
        result = validate_manifest(manifest, PLUGINFORGE_MANIFEST_SCHEMA)
        self.assertFalse(result.is_valid)

    def test_invalid_format_enum(self):
        """Test invalid format enum value."""
        manifest = {
            "name": "test-plugin",
            "version": "1.0.0",
            "description": "A test plugin",
            "format": "invalid-format",
            "entry": "main.py",
        }
        result = validate_manifest(manifest, PLUGINFORGE_MANIFEST_SCHEMA)
        self.assertFalse(result.is_valid)

    def test_empty_string_field(self):
        """Test empty string field."""
        manifest = {
            "name": "",
            "version": "1.0.0",
            "description": "A test plugin",
            "format": "pluginforge",
            "entry": "main.py",
        }
        result = validate_manifest(manifest, PLUGINFORGE_MANIFEST_SCHEMA)
        self.assertFalse(result.is_valid)


class TestHashing(unittest.TestCase):
    """Test hash utilities."""

    def test_string_sha256(self):
        """Test string hashing."""
        h1 = string_sha256("hello")
        h2 = string_sha256("hello")
        h3 = string_sha256("world")
        self.assertEqual(h1, h2)
        self.assertNotEqual(h1, h3)
        self.assertEqual(len(h1), 64)

    def test_file_sha256(self):
        """Test file hashing."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("test content")
            f.flush()
            h = file_sha256(f.name)
            self.assertEqual(len(h), 64)
            os.unlink(f.name)


class TestValidationResult(unittest.TestCase):
    """Test ValidationResult class."""

    def test_empty_result_is_valid(self):
        """Test empty result is valid."""
        result = ValidationResult()
        self.assertTrue(result.is_valid)
        self.assertEqual(result.total_issues, 0)

    def test_with_errors(self):
        """Test result with errors."""
        result = ValidationResult()
        result.add_error("field", "error message")
        self.assertFalse(result.is_valid)
        self.assertEqual(result.total_issues, 1)

    def test_with_warnings(self):
        """Test result with warnings."""
        result = ValidationResult()
        result.add_warning("field", "warning message")
        self.assertTrue(result.is_valid)
        self.assertEqual(result.total_issues, 1)

    def test_mixed_issues(self):
        """Test result with mixed issues."""
        result = ValidationResult()
        result.add_error("f1", "error")
        result.add_warning("f2", "warning")
        result.add_info("f3", "info")
        self.assertFalse(result.is_valid)
        self.assertEqual(len(result.errors), 1)
        self.assertEqual(len(result.warnings), 1)
        self.assertEqual(len(result.infos), 1)
        self.assertEqual(result.total_issues, 3)


class TestScaffolder(unittest.TestCase):
    """Test plugin scaffolding."""

    def setUp(self):
        """Set up temp directory for tests."""
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        """Clean up temp directory."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_list_templates(self):
        """Test listing templates."""
        templates = list_templates()
        self.assertTrue(len(templates) >= 4)
        keys = [t["key"] for t in templates]
        self.assertIn("pluginforge-python", keys)
        self.assertIn("pluginforge-typescript", keys)
        self.assertIn("mcp-server-python", keys)
        self.assertIn("codex-plugin", keys)

    def test_create_plugin_python(self):
        """Test creating a Python plugin."""
        success = create_plugin(
            name="test-plugin",
            output_dir=self.temp_dir,
            template="pluginforge-python",
            description="Test plugin",
        )
        self.assertTrue(success)
        plugin_dir = os.path.join(self.temp_dir, "test-plugin")
        self.assertTrue(os.path.exists(plugin_dir))
        self.assertTrue(os.path.exists(os.path.join(plugin_dir, "plugin.json")))
        self.assertTrue(os.path.exists(os.path.join(plugin_dir, "main.py")))
        self.assertTrue(os.path.exists(os.path.join(plugin_dir, "README.md")))

    def test_create_plugin_typescript(self):
        """Test creating a TypeScript plugin."""
        success = create_plugin(
            name="test-ts-plugin",
            output_dir=self.temp_dir,
            template="pluginforge-typescript",
        )
        self.assertTrue(success)
        plugin_dir = os.path.join(self.temp_dir, "test-ts-plugin")
        self.assertTrue(os.path.exists(os.path.join(plugin_dir, "tsconfig.json")))
        self.assertTrue(os.path.exists(os.path.join(plugin_dir, "package.json")))

    def test_create_plugin_mcp(self):
        """Test creating an MCP server plugin."""
        success = create_plugin(
            name="test-mcp",
            output_dir=self.temp_dir,
            template="mcp-server-python",
        )
        self.assertTrue(success)
        plugin_dir = os.path.join(self.temp_dir, "test-mcp")
        self.assertTrue(os.path.exists(os.path.join(plugin_dir, "mcp.json")))
        self.assertTrue(os.path.exists(os.path.join(plugin_dir, "server.py")))

    def test_create_plugin_invalid_name(self):
        """Test creating plugin with invalid name."""
        success = create_plugin(
            name="",
            output_dir=self.temp_dir,
        )
        self.assertFalse(success)

    def test_create_plugin_unknown_template(self):
        """Test creating plugin with unknown template."""
        success = create_plugin(
            name="test",
            output_dir=self.temp_dir,
            template="nonexistent",
        )
        self.assertFalse(success)

    def test_create_plugin_duplicate(self):
        """Test creating plugin with duplicate name."""
        create_plugin(name="dup-test", output_dir=self.temp_dir)
        success = create_plugin(name="dup-test", output_dir=self.temp_dir)
        self.assertFalse(success)

    def test_manifest_replacements(self):
        """Test that template variables are replaced."""
        create_plugin(
            name="replacement-test",
            output_dir=self.temp_dir,
            description="My Test Description",
            author="Test Author",
        )
        manifest_path = os.path.join(self.temp_dir, "replacement-test", "plugin.json")
        with open(manifest_path, 'r') as f:
            manifest = json.load(f)
        self.assertEqual(manifest["name"], "replacement-test")
        self.assertEqual(manifest["description"], "My Test Description")
        self.assertEqual(manifest["author"], "Test Author")


class TestDirectoryValidation(unittest.TestCase):
    """Test directory validation."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_validate_valid_plugin_dir(self):
        """Test validating a valid plugin directory."""
        create_plugin(name="valid-test", output_dir=self.temp_dir)
        result = validate_plugin_directory(os.path.join(self.temp_dir, "valid-test"))
        self.assertTrue(result.is_valid)

    def test_validate_nonexistent_dir(self):
        """Test validating nonexistent directory."""
        result = validate_plugin_directory("/nonexistent/path")
        self.assertFalse(result.is_valid)

    def test_validate_empty_dir(self):
        """Test validating empty directory."""
        empty_dir = os.path.join(self.temp_dir, "empty")
        os.makedirs(empty_dir)
        result = validate_plugin_directory(empty_dir)
        self.assertFalse(result.is_valid)


class TestRegistry(unittest.TestCase):
    """Test plugin registry."""

    def setUp(self):
        self.temp_home = tempfile.mkdtemp()
        self._original_home = PLUGINFORGE_HOME
        # Monkey-patch for testing
        import pluginforge.core.utils as utils
        utils.PLUGINFORGE_HOME = self.temp_home
        utils.PLUGINFORGE_CONFIG = os.path.join(self.temp_home, "config.json")
        utils.PLUGINFORGE_REGISTRY = os.path.join(self.temp_home, "registry.json")
        utils.PLUGINFORGE_SANDBOX = os.path.join(self.temp_home, "sandbox")

    def tearDown(self):
        shutil.rmtree(self.temp_home, ignore_errors=True)
        import pluginforge.core.utils as utils
        utils.PLUGINFORGE_HOME = self._original_home

    def test_init_registry(self):
        """Test registry initialization."""
        registry = init_registry()
        self.assertIn("plugins", registry)
        self.assertEqual(registry["plugins"], [])

    def test_register_and_list(self):
        """Test registering and listing plugins."""
        plugin_dir = tempfile.mkdtemp()
        # Create a minimal plugin
        manifest = {
            "name": "test-reg",
            "version": "1.0.0",
            "description": "Test",
            "format": "pluginforge",
            "entry": "main.py",
        }
        with open(os.path.join(plugin_dir, "plugin.json"), 'w') as f:
            json.dump(manifest, f)
        with open(os.path.join(plugin_dir, "main.py"), 'w') as f:
            f.write("# test")

        success = register_plugin(plugin_dir, manifest)
        self.assertTrue(success)

        plugins = list_registered_plugins()
        self.assertEqual(len(plugins), 1)
        self.assertEqual(plugins[0]["name"], "test-reg")

        shutil.rmtree(plugin_dir)

    def test_unregister(self):
        """Test unregistering a plugin."""
        plugin_dir = tempfile.mkdtemp()
        manifest = {"name": "unreg-test", "version": "1.0.0", "description": "Test", "format": "pluginforge", "entry": "main.py"}
        with open(os.path.join(plugin_dir, "plugin.json"), 'w') as f:
            json.dump(manifest, f)
        with open(os.path.join(plugin_dir, "main.py"), 'w') as f:
            f.write("# test")

        register_plugin(plugin_dir, manifest)
        success = unregister_plugin("unreg-test")
        self.assertTrue(success)
        self.assertEqual(len(list_registered_plugins()), 0)

        shutil.rmtree(plugin_dir)

    def test_unregister_nonexistent(self):
        """Test unregistering nonexistent plugin."""
        success = unregister_plugin("nonexistent")
        self.assertFalse(success)


if __name__ == '__main__':
    unittest.main()
