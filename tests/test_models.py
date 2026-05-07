"""Tests for data models."""

import pytest
from datetime import datetime
from eos_mcp.models.base import EosBaseModel


class TestEosBaseModel:
    """Test the base model class."""

    def test_initialization(self):
        """Test model initialization."""
        model = EosBaseModel(uid="test-1", number=5.0, label="Test")

        assert model.uid == "test-1"
        assert model.number == 5.0
        assert model.label == "Test"
        assert isinstance(model.last_updated, datetime)

    def test_initialization_without_label(self):
        """Test model initialization without label."""
        model = EosBaseModel(uid="test-2", number=10.5)

        assert model.uid == "test-2"
        assert model.number == 10.5
        assert model.label is None

    def test_to_dict(self):
        """Test model serialization to dict."""
        model = EosBaseModel(uid="test-3", number=15.0, label="Label")
        data = model.to_dict()

        assert data["uid"] == "test-3"
        assert data["number"] == 15.0
        assert data["label"] == "Label"
        assert "last_updated" in data

    def test_from_dict(self):
        """Test model deserialization from dict."""
        data = {
            "uid": "test-4",
            "number": 20.0,
            "label": "Test Label",
            "last_updated": "2024-01-01T12:00:00"
        }

        model = EosBaseModel.from_dict(data)

        assert model.uid == "test-4"
        assert model.number == 20.0
        assert model.label == "Test Label"
        assert isinstance(model.last_updated, datetime)

    def test_decimal_number(self):
        """Test model with decimal number."""
        model = EosBaseModel(uid="test-5", number=5.5)

        assert model.number == 5.5
        assert isinstance(model.number, float)
