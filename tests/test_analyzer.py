"""Tests for show data analyzer."""

import pytest
from eos_mcp.state.cache import ShowDataCache
from eos_mcp.state.analyzer import ShowDataAnalyzer


class TestShowDataAnalyzer:
    """Test the show data analyzer."""

    @pytest.fixture
    def cache(self):
        """Create a cache for testing."""
        return ShowDataCache()

    @pytest.fixture
    def analyzer(self, cache):
        """Create an analyzer for testing."""
        return ShowDataAnalyzer(cache)

    def test_initialization(self, analyzer, cache):
        """Test analyzer initialization."""
        assert analyzer.cache is cache

    def test_find_channels_in_preset_not_found(self, analyzer):
        """Test finding channels in non-existent preset."""
        result = analyzer.find_channels_in_preset("focus", 23.0)

        assert "error" in result
        assert result["preset_type"] == "focus"
        assert result["preset_number"] == 23.0

    def test_find_presets_in_cue_range_not_found(self, analyzer):
        """Test finding presets in non-existent cue range."""
        result = analyzer.find_presets_in_cue_range(1.0, 123.0, 154.0)

        assert "error" in result
        assert result["list_number"] == 1.0

    def test_find_cues_using_channel_empty(self, analyzer):
        """Test finding cues using channel with no results."""
        result = analyzer.find_cues_using_channel(3)

        assert result["channel"] == 3
        assert result["usage_count"] == 0
        assert result["cues"] == []

    def test_analyze_channel_usage_not_found(self, analyzer):
        """Test analyzing non-existent channel."""
        result = analyzer.analyze_channel_usage(15)

        assert result["channel"] == 15
        assert result["patch_info"] == {}
        assert result["used_in_cues"] == []
        assert result["statistics"]["total_cue_usage"] == 0

    def test_compare_cues_not_found(self, analyzer):
        """Test comparing non-existent cues."""
        result = analyzer.compare_cues(1.0, 10.0, 20.0)

        assert "error" in result
        assert result["list"] == 1.0
        assert result["cue1"] == 10.0
        assert result["cue2"] == 20.0

    def test_search_by_label_empty(self, analyzer):
        """Test searching with no results."""
        result = analyzer.search_by_label("test")

        assert result["search_term"] == "test"
        assert result["total_results"] == 0
        assert len(result["results"]["cues"]) == 0
        assert len(result["results"]["groups"]) == 0
        assert len(result["results"]["presets"]) == 0

    def test_search_by_label_case_insensitive(self, analyzer, cache):
        """Test case-insensitive label search."""
        # Add some test data
        cache.update_cue_list(1.0, [{
            "cue_number": 5.0,
            "data": {"label": ["DOWNSTAGE Scene"]}
        }])

        result = analyzer.search_by_label("downstage")

        assert result["total_results"] >= 1
        assert any("downstage" in str(c).lower() for c in result["results"]["cues"])
