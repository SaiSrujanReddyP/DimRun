import pytest
from app.config_validator import ConfigValidator


def test_validate_list_field_json():
    """Test JSON format validation"""
    assert ConfigValidator.validate_list_field("test", '[".zip"]')
    assert ConfigValidator.validate_list_field("test", '["http://localhost:3000"]')
    assert not ConfigValidator.validate_list_field("test", '[invalid json')


def test_validate_list_field_comma_separated():
    """Test comma-separated format validation"""
    assert ConfigValidator.validate_list_field("test", ".zip,.tar.gz")
    assert ConfigValidator.validate_list_field("test", "http://localhost:3000,http://127.0.0.1:3000")


def test_validate_list_field_single_value():
    """Test single value validation"""
    assert ConfigValidator.validate_list_field("test", ".zip")
    assert ConfigValidator.validate_list_field("test", "http://localhost:3000")


def test_validate_list_field_empty():
    """Test empty value validation"""
    assert ConfigValidator.validate_list_field("test", "")
    assert ConfigValidator.validate_list_field("test", "   ")


def test_fix_list_field_format_json():
    """Test JSON format conversion"""
    result = ConfigValidator.fix_list_field_format('[".zip"]')
    assert result == '[".zip"]'


def test_fix_list_field_format_comma():
    """Test comma-separated to JSON conversion"""
    result = ConfigValidator.fix_list_field_format(".zip,.tar.gz")
    assert '".zip"' in result
    assert '".tar.gz"' in result


def test_fix_list_field_format_single():
    """Test single value to JSON conversion"""
    result = ConfigValidator.fix_list_field_format(".zip")
    assert result == '[".zip"]'


def test_fix_list_field_format_empty():
    """Test empty value conversion"""
    result = ConfigValidator.fix_list_field_format("")
    assert result == "[]"
