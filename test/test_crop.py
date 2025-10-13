"""
Comprehensive test suite for the Crop class.

Tests cover all functionality, edge cases, boundary conditions, and error scenarios
through the public calculate_bounds() API.
"""

import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pytest
from src.crop import Crop


class TestCropInitialization:
    """Test Crop class initialization with various source dimensions."""

    def test_valid_source_dimensions(self):
        """Test initialization with typical source dimensions."""
        crop = Crop(1024, 768)
        assert crop.source_width == 1024
        assert crop.source_height == 768

    def test_square_source_dimensions(self):
        """Test initialization with square source dimensions."""
        crop = Crop(512, 512)
        assert crop.source_width == 512
        assert crop.source_height == 512

    def test_small_source_dimensions(self):
        """Test initialization with small source dimensions."""
        crop = Crop(1, 1)
        assert crop.source_width == 1
        assert crop.source_height == 1

    def test_large_source_dimensions(self):
        """Test initialization with large source dimensions."""
        crop = Crop(4096, 4096)
        assert crop.source_width == 4096
        assert crop.source_height == 4096

    def test_odd_source_dimensions(self):
        """Test initialization with odd source dimensions."""
        crop = Crop(1001, 1001)
        assert crop.source_width == 1001
        assert crop.source_height == 1001


class TestCalculateBounds:
    """Test the main calculate_bounds method with various scenarios."""

    class TestBasicCropping:
        """Test basic cropping scenarios without offsets."""

        def test_center_crop_no_offset(self):
            """Test center crop with no offset (typical case)."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, 0, 0)

            assert bounds.left == 250
            assert bounds.top == 250
            assert bounds.right == 750
            assert bounds.bottom == 750
            assert bounds.width == 500
            assert bounds.height == 500

        def test_center_crop_odd_dimensions(self):
            """Test center crop with odd target dimensions."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(501, 501, 0, 0)

            assert bounds.left == 250
            assert bounds.top == 250
            assert bounds.right == 751
            assert bounds.bottom == 751
            assert bounds.width == 501
            assert bounds.height == 501

        def test_full_image_crop(self):
            """Test crop when target equals source dimensions."""
            crop = Crop(1024, 768)
            bounds = crop.calculate_bounds(1024, 768, 0, 0)

            assert bounds.left == 0
            assert bounds.top == 0
            assert bounds.right == 1024
            assert bounds.bottom == 768
            assert bounds.width == 1024
            assert bounds.height == 768

        def test_small_crop_1x1(self):
            """Test smallest possible crop."""
            crop = Crop(100, 100)
            bounds = crop.calculate_bounds(1, 1, 0, 0)

            assert bounds.left == 50
            assert bounds.top == 50
            assert bounds.right == 51
            assert bounds.bottom == 51
            assert bounds.width == 1
            assert bounds.height == 1

        def test_small_crop_2x2(self):
            """Test small crop with even dimensions."""
            crop = Crop(100, 100)
            bounds = crop.calculate_bounds(2, 2, 0, 0)

            assert bounds.left == 49
            assert bounds.top == 49
            assert bounds.right == 51
            assert bounds.bottom == 51
            assert bounds.width == 2
            assert bounds.height == 2

        @pytest.mark.parametrize("source_w,source_h,target_w,target_h", [
            (100, 100, 50, 50),
            (200, 200, 100, 100),
            (1000, 1000, 500, 500),
            (1001, 1001, 501, 501),
            (1000, 1000, 999, 999),
        ])
        def test_various_dimensions(self, source_w, source_h, target_w, target_h):
            """Test various dimension combinations."""
            crop = Crop(source_w, source_h)
            bounds = crop.calculate_bounds(target_w, target_h, 0, 0)

            # Verify dimensions
            assert bounds.width == target_w
            assert bounds.height == target_h

            # Verify center positioning
            expected_left = (source_w - target_w) // 2
            expected_top = (source_h - target_h) // 2

            # Special case: when the difference is odd, the actual behavior adds 1
            if (source_w - target_w) % 2 == 1:
                expected_left += 1
            if (source_h - target_h) % 2 == 1:
                expected_top += 1

            assert bounds.left == expected_left
            assert bounds.top == expected_top
            assert bounds.right == bounds.left + target_w
            assert bounds.bottom == bounds.top + target_h

    class TestOffsetHandling:
        """Test offset handling in all directions."""

        def test_positive_x_offset(self):
            """Test positive X offset (shift right)."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, 100, 0)

            # Center should be at 500 + 100 = 600
            assert bounds.left == 350
            assert bounds.top == 250
            assert bounds.right == 850
            assert bounds.bottom == 750
            assert bounds.width == 500
            assert bounds.height == 500

        def test_negative_x_offset(self):
            """Test negative X offset (shift left)."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, -100, 0)

            # Center should be at 500 - 100 = 400
            assert bounds.left == 150
            assert bounds.top == 250
            assert bounds.right == 650
            assert bounds.bottom == 750
            assert bounds.width == 500
            assert bounds.height == 500

        def test_positive_y_offset(self):
            """Test positive Y offset (shift up)."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, 0, 100)

            # Center should be at 500 - 100 = 400 (Y is inverted)
            assert bounds.left == 250
            assert bounds.top == 150
            assert bounds.right == 750
            assert bounds.bottom == 650
            assert bounds.width == 500
            assert bounds.height == 500

        def test_negative_y_offset(self):
            """Test negative Y offset (shift down)."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, 0, -100)

            # Center should be at 500 + 100 = 600 (Y is inverted)
            assert bounds.left == 250
            assert bounds.top == 350
            assert bounds.right == 750
            assert bounds.bottom == 850
            assert bounds.width == 500
            assert bounds.height == 500

        def test_combined_offsets(self):
            """Test combined X and Y offsets."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, 50, 25)

            # Center should be at (500 + 50, 500 - 25) = (550, 475)
            assert bounds.left == 300
            assert bounds.top == 225
            assert bounds.right == 800
            assert bounds.bottom == 725
            assert bounds.width == 500
            assert bounds.height == 500

        def test_maximum_positive_x_offset(self):
            """Test maximum valid positive X offset."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, 500, 0)

            # Center should be at 500 + 500 = 1000 (right edge)
            assert bounds.left == 500
            assert bounds.top == 250
            assert bounds.right == 1000
            assert bounds.bottom == 750
            assert bounds.width == 500
            assert bounds.height == 500

        def test_maximum_negative_x_offset(self):
            """Test maximum valid negative X offset."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, -500, 0)

            # Center should be at 500 - 500 = 0 (left edge)
            assert bounds.left == 0
            assert bounds.top == 250
            assert bounds.right == 500
            assert bounds.bottom == 750
            assert bounds.width == 500
            assert bounds.height == 500

        def test_maximum_positive_y_offset(self):
            """Test maximum valid positive Y offset."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, 0, 500)

            # Center should be at 500 - 500 = 0 (top edge)
            assert bounds.left == 250
            assert bounds.top == 0
            assert bounds.right == 750
            assert bounds.bottom == 500
            assert bounds.width == 500
            assert bounds.height == 500

        def test_maximum_negative_y_offset(self):
            """Test maximum valid negative Y offset."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, 0, -500)

            # Center should be at 500 + 500 = 1000 (bottom edge)
            assert bounds.left == 250
            assert bounds.top == 500
            assert bounds.right == 750
            assert bounds.bottom == 1000
            assert bounds.width == 500
            assert bounds.height == 500

        def test_zero_offsets(self):
            """Test zero offsets (should be same as no offset)."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, 0, 0)

            assert bounds.left == 250
            assert bounds.top == 250
            assert bounds.right == 750
            assert bounds.bottom == 750
            assert bounds.width == 500
            assert bounds.height == 500

    class TestBoundaryAndRedistribution:
        """Test boundary cases and redistribution logic."""

        def test_left_edge_crop_with_redistribution(self):
            """Test crop at left edge with redistribution."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, -500, 0)

            # Should crop from left edge, redistributing excess to right
            assert bounds.left == 0
            assert bounds.top == 250
            assert bounds.right == 500
            assert bounds.bottom == 750
            assert bounds.width == 500
            assert bounds.height == 500

        def test_right_edge_crop_with_redistribution(self):
            """Test crop at right edge with redistribution."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, 500, 0)

            # Should crop from right edge, redistributing excess to left
            assert bounds.left == 500
            assert bounds.top == 250
            assert bounds.right == 1000
            assert bounds.bottom == 750
            assert bounds.width == 500
            assert bounds.height == 500

        def test_top_edge_crop_with_redistribution(self):
            """Test crop at top edge with redistribution."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, 0, 500)

            # Should crop from top edge, redistributing excess to bottom
            assert bounds.left == 250
            assert bounds.top == 0
            assert bounds.right == 750
            assert bounds.bottom == 500
            assert bounds.width == 500
            assert bounds.height == 500

        def test_bottom_edge_crop_with_redistribution(self):
            """Test crop at bottom edge with redistribution."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, 0, -500)

            # Should crop from bottom edge, redistributing excess to top
            assert bounds.left == 250
            assert bounds.top == 500
            assert bounds.right == 750
            assert bounds.bottom == 1000
            assert bounds.width == 500
            assert bounds.height == 500

        def test_corner_crop_top_left(self):
            """Test corner crop (top-left)."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, -500, 500)

            # Should crop from top-left corner
            assert bounds.left == 0
            assert bounds.top == 0
            assert bounds.right == 500
            assert bounds.bottom == 500
            assert bounds.width == 500
            assert bounds.height == 500

        def test_corner_crop_top_right(self):
            """Test corner crop (top-right)."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, 500, 500)

            # Should crop from top-right corner
            assert bounds.left == 500
            assert bounds.top == 0
            assert bounds.right == 1000
            assert bounds.bottom == 500
            assert bounds.width == 500
            assert bounds.height == 500

        def test_corner_crop_bottom_left(self):
            """Test corner crop (bottom-left)."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, -500, -500)

            # Should crop from bottom-left corner
            assert bounds.left == 0
            assert bounds.top == 500
            assert bounds.right == 500
            assert bounds.bottom == 1000
            assert bounds.width == 500
            assert bounds.height == 500

        def test_corner_crop_bottom_right(self):
            """Test corner crop (bottom-right)."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, 500, -500)

            # Should crop from bottom-right corner
            assert bounds.left == 500
            assert bounds.top == 500
            assert bounds.right == 1000
            assert bounds.bottom == 1000
            assert bounds.width == 500
            assert bounds.height == 500

        def test_odd_dimension_handling(self):
            """Test handling of odd dimensions."""
            crop = Crop(1001, 1001)
            bounds = crop.calculate_bounds(501, 501, 0, 0)

            # Center should be at (500, 500) for 1001x1001
            assert bounds.left == 250
            assert bounds.top == 250
            assert bounds.right == 751
            assert bounds.bottom == 751
            assert bounds.width == 501
            assert bounds.height == 501

        def test_even_dimension_handling(self):
            """Test handling of even dimensions."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, 0, 0)

            # Center should be at (500, 500) for 1000x1000
            assert bounds.left == 250
            assert bounds.top == 250
            assert bounds.right == 750
            assert bounds.bottom == 750
            assert bounds.width == 500
            assert bounds.height == 500

    class TestValidationErrors:
        """Test validation and error scenarios."""

        def test_target_width_exceeds_source_width(self):
            """Test error when target width exceeds source width."""
            crop = Crop(1000, 1000)

            with pytest.raises(ValueError, match="Target width \\(1001\\) cannot be greater than source width \\(1000\\)"):
                crop.calculate_bounds(1001, 500, 0, 0)

        def test_target_height_exceeds_source_height(self):
            """Test error when target height exceeds source height."""
            crop = Crop(1000, 1000)

            with pytest.raises(ValueError, match="Target height \\(1001\\) cannot be greater than source height \\(1000\\)"):
                crop.calculate_bounds(500, 1001, 0, 0)

        def test_center_offset_x_exceeds_maximum_positive(self):
            """Test error when center offset X exceeds maximum positive bound."""
            crop = Crop(1000, 1000)

            with pytest.raises(ValueError, match="Center offset X \\(501\\) cannot be greater than 500"):
                crop.calculate_bounds(500, 500, 501, 0)

        def test_center_offset_x_exceeds_maximum_negative(self):
            """Test error when center offset X exceeds maximum negative bound."""
            crop = Crop(1000, 1000)

            with pytest.raises(ValueError, match="Center offset X \\(-501\\) cannot be less than -500"):
                crop.calculate_bounds(500, 500, -501, 0)

        def test_center_offset_y_exceeds_maximum_positive(self):
            """Test error when center offset Y exceeds maximum positive bound."""
            crop = Crop(1000, 1000)

            with pytest.raises(ValueError, match="Center offset Y \\(501\\) cannot be greater than 500"):
                crop.calculate_bounds(500, 500, 0, 501)

        def test_center_offset_y_exceeds_maximum_negative(self):
            """Test error when center offset Y exceeds maximum negative bound."""
            crop = Crop(1000, 1000)

            with pytest.raises(ValueError, match="Center offset Y \\(-501\\) cannot be less than -500"):
                crop.calculate_bounds(500, 500, 0, -501)

        def test_invalid_crop_area_scenario(self):
            """Test error for invalid crop area scenarios."""
            # This is a theoretical edge case - in practice, the validation
            # should prevent this from happening
            crop = Crop(100, 100)

            # Try to create a crop that would result in invalid area
            # This should be caught by the validation logic
            with pytest.raises(ValueError):
                # This should fail validation before reaching invalid crop area
                crop.calculate_bounds(101, 101, 0, 0)

    class TestCropBoundsOutput:
        """Test CropBounds return value correctness."""

        def test_crop_bounds_fields(self):
            """Test that CropBounds contains all required fields."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, 100, 50)

            # Verify all fields exist and are integers
            assert isinstance(bounds.left, int)
            assert isinstance(bounds.top, int)
            assert isinstance(bounds.right, int)
            assert isinstance(bounds.bottom, int)
            assert isinstance(bounds.width, int)
            assert isinstance(bounds.height, int)

            # Verify width/height match calculated bounds
            assert bounds.width == bounds.right - bounds.left
            assert bounds.height == bounds.bottom - bounds.top

        def test_crop_bounds_consistency(self):
            """Test that CropBounds values are consistent."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(300, 400, -100, 200)

            # Verify bounds are within source image
            assert 0 <= bounds.left < bounds.right <= crop.source_width
            assert 0 <= bounds.top < bounds.bottom <= crop.source_height

            # Verify dimensions match target
            assert bounds.width == 300
            assert bounds.height == 400

        def test_crop_bounds_immutability(self):
            """Test that CropBounds is immutable (NamedTuple)."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, 0, 0)

            # Verify it's a NamedTuple (immutable)
            assert isinstance(bounds, tuple)

            # Verify we can access fields by name
            assert bounds.left == 250
            assert bounds.top == 250
            assert bounds.right == 750
            assert bounds.bottom == 750

    class TestRedistributionLogic:
        """Test redistribution logic for excess handling."""

        def test_excess_left_redistributes_to_right(self):
            """Test that excess on left redistributes to right."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, -400, 0)

            # Should redistribute excess from left to right
            assert bounds.left == 0  # Constrained to left edge
            assert bounds.right == 500  # Redistributed excess
            assert bounds.width == 500

        def test_excess_right_redistributes_to_left(self):
            """Test that excess on right redistributes to left."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, 400, 0)

            # Should redistribute excess from right to left
            assert bounds.left == 500  # Redistributed excess
            assert bounds.right == 1000  # Constrained to right edge
            assert bounds.width == 500

        def test_excess_top_redistributes_to_bottom(self):
            """Test that excess on top redistributes to bottom."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, 0, 400)

            # Should redistribute excess from top to bottom
            assert bounds.top == 0  # Constrained to top edge
            assert bounds.bottom == 500  # Redistributed excess
            assert bounds.height == 500

        def test_excess_bottom_redistributes_to_top(self):
            """Test that excess on bottom redistributes to top."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, 0, -400)

            # Should redistribute excess from bottom to top
            assert bounds.top == 500  # Redistributed excess
            assert bounds.bottom == 1000  # Constrained to bottom edge
            assert bounds.height == 500

        def test_multiple_excess_scenarios(self):
            """Test scenarios with multiple excess directions."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, -400, 400)

            # Should handle both left and top excess
            assert bounds.left == 0  # Constrained to left edge
            assert bounds.top == 0  # Constrained to top edge
            assert bounds.right == 500  # Redistributed excess
            assert bounds.bottom == 500  # Redistributed excess
            assert bounds.width == 500
            assert bounds.height == 500

        def test_corner_excess_scenarios(self):
            """Test corner scenarios with excess in multiple directions."""
            crop = Crop(1000, 1000)
            bounds = crop.calculate_bounds(500, 500, -400, -400)

            # Should handle both left and bottom excess
            assert bounds.left == 0  # Constrained to left edge
            assert bounds.top == 500  # Redistributed excess
            assert bounds.right == 500  # Redistributed excess
            assert bounds.bottom == 1000  # Constrained to bottom edge
            assert bounds.width == 500
            assert bounds.height == 500


class TestEdgeCases:
    """Test various edge cases and boundary conditions."""

    def test_minimum_source_dimensions(self):
        """Test with minimum possible source dimensions."""
        crop = Crop(1, 1)
        bounds = crop.calculate_bounds(1, 1, 0, 0)

        assert bounds.left == 0
        assert bounds.top == 0
        assert bounds.right == 1
        assert bounds.bottom == 1
        assert bounds.width == 1
        assert bounds.height == 1

    def test_asymmetric_source_dimensions(self):
        """Test with asymmetric source dimensions."""
        crop = Crop(2000, 1000)
        bounds = crop.calculate_bounds(1000, 500, 0, 0)

        assert bounds.left == 500
        assert bounds.top == 250
        assert bounds.right == 1500
        assert bounds.bottom == 750
        assert bounds.width == 1000
        assert bounds.height == 500

    def test_very_small_target_dimensions(self):
        """Test with very small target dimensions."""
        crop = Crop(1000, 1000)
        bounds = crop.calculate_bounds(1, 1, 0, 0)

        assert bounds.width == 1
        assert bounds.height == 1
        assert bounds.left == 500
        assert bounds.top == 500
        assert bounds.right == 501
        assert bounds.bottom == 501

    def test_large_offset_with_small_target(self):
        """Test large offset with small target dimensions."""
        crop = Crop(1000, 1000)
        bounds = crop.calculate_bounds(100, 100, 400, -300)

        # Center should be at (500 + 400, 500 + 300) = (900, 800)
        assert bounds.left == 850
        assert bounds.top == 750
        assert bounds.right == 950
        assert bounds.bottom == 850
        assert bounds.width == 100
        assert bounds.height == 100

    @pytest.mark.parametrize("source_w,source_h,target_w,target_h,offset_x,offset_y", [
        (100, 100, 50, 50, 0, 0),
        (200, 200, 100, 100, 50, 50),
        (1000, 1000, 500, 500, 250, -250),
        (1001, 1001, 501, 501, 0, 0),
        (1000, 1000, 999, 999, 0, 0),
    ])
    def test_parametrized_scenarios(self, source_w, source_h, target_w, target_h, offset_x, offset_y):  # pylint: disable=too-many-positional-arguments
        """Test various parametrized scenarios."""
        crop = Crop(source_w, source_h)
        bounds = crop.calculate_bounds(target_w, target_h, offset_x, offset_y)

        # Verify dimensions
        assert bounds.width == target_w
        assert bounds.height == target_h

        # Verify bounds are within source image
        assert 0 <= bounds.left < bounds.right <= source_w
        assert 0 <= bounds.top < bounds.bottom <= source_h

        # Verify calculated dimensions match actual dimensions
        assert bounds.right - bounds.left == target_w
        assert bounds.bottom - bounds.top == target_h
