""" Pure calculation module for center-based cropping with offset """
from typing import Tuple, NamedTuple


class CropBounds(NamedTuple):
    """Result of crop calculation containing all boundary information"""
    left: int
    top: int
    right: int
    bottom: int
    width: int
    height: int


class Crop:
    """
    Pure calculation class for center-based cropping with offset.
    Handles validation, boundary calculation, and smart redistribution.
    """

    def __init__(self, source_width: int, source_height: int):
        """
        Initialize with source image dimensions.

        Args:
            source_width: Width of the source image
            source_height: Height of the source image
        """
        self.source_width = source_width
        self.source_height = source_height

    def calculate_bounds(
        self,
        target_width: int,
        target_height: int,
        center_offset_x: int,
        center_offset_y: int
    ) -> CropBounds:
        """
        Public method: Calculate crop boundaries for center-based cropping with offset.

        Args:
            target_width: Desired width of the cropped image
            target_height: Desired height of the cropped image
            center_offset_x: Horizontal offset from true center (positive = right)
            center_offset_y: Vertical offset from true center (positive = up)

        Returns:
            CropBounds containing left, top, right, bottom, width, height

        Raises:
            ValueError: If inputs are invalid or crop would be impossible
        """
        self._validate_targets(target_width, target_height)
        center_x, center_y = self._calculate_center(center_offset_x, center_offset_y)

        # Calculate ideal bounds and excess in one step to reduce local variables
        ideal_bounds = self._calculate_ideal_bounds(center_x, center_y, target_width, target_height)
        excess = self._calculate_excess(*ideal_bounds)
        final_bounds = self._redistribute_excess(ideal_bounds, excess)
        final_bounds = self._constrain_to_bounds(*final_bounds)
        self._validate_crop_area(*final_bounds)

        return CropBounds(
            left=final_bounds[0],
            top=final_bounds[1],
            right=final_bounds[2],
            bottom=final_bounds[3],
            width=final_bounds[2] - final_bounds[0],
            height=final_bounds[3] - final_bounds[1]
        )

    def _validate_targets(self, target_width: int, target_height: int) -> None:
        """Validate target dimensions"""
        if target_width > self.source_width:
            raise ValueError(
                f"Target width ({target_width}) cannot be greater than source width ({self.source_width})"
            )
        if target_height > self.source_height:
            raise ValueError(
                f"Target height ({target_height}) cannot be greater than source height ({self.source_height})"
            )

    def _calculate_center(self, center_offset_x: int, center_offset_y: int) -> Tuple[int, int]:
        """Calculate center point with offset validation"""
        center_x = self.source_width // 2 + center_offset_x
        center_y = self.source_height // 2 - center_offset_y

        # Validate center offset bounds - ensure center point stays within image
        max_offset_x = self.source_width // 2
        max_offset_y = self.source_height // 2

        if center_offset_x > max_offset_x:
            raise ValueError(
                f"Center offset X ({center_offset_x}) cannot be greater than {max_offset_x} "
                f"(half the source width)"
            )
        if center_offset_x < -max_offset_x:
            raise ValueError(
                f"Center offset X ({center_offset_x}) cannot be less than {-max_offset_x} "
                f"(half the source width)"
            )
        if center_offset_y > max_offset_y:
            raise ValueError(
                f"Center offset Y ({center_offset_y}) cannot be greater than {max_offset_y} "
                f"(half the source height)"
            )
        if center_offset_y < -max_offset_y:
            raise ValueError(
                f"Center offset Y ({center_offset_y}) cannot be less than {-max_offset_y} "
                f"(half the source height)"
            )

        return center_x, center_y

    def _calculate_ideal_bounds(
        self, center_x: int, center_y: int, target_width: int, target_height: int
    ) -> Tuple[int, int, int, int]:
        """Calculate ideal crop boundaries"""
        half_width = target_width // 2
        half_height = target_height // 2

        ideal_left = center_x - half_width
        ideal_top = center_y - half_height
        ideal_right = center_x + half_width
        ideal_bottom = center_y + half_height

        # Adjust for odd dimensions
        if target_width % 2 == 1:
            ideal_right += 1
        if target_height % 2 == 1:
            ideal_bottom += 1

        return ideal_left, ideal_top, ideal_right, ideal_bottom

    def _calculate_excess(
        self, ideal_left: int, ideal_top: int, ideal_right: int, ideal_bottom: int
    ) -> Tuple[int, int, int, int]:
        """Calculate excess for each edge"""
        left_excess = max(0, -ideal_left)
        right_excess = max(0, ideal_right - self.source_width)
        top_excess = max(0, -ideal_top)
        bottom_excess = max(0, ideal_bottom - self.source_height)

        return left_excess, right_excess, top_excess, bottom_excess

    def _redistribute_excess(
        self,
        ideal_bounds: Tuple[int, int, int, int],
        excess: Tuple[int, int, int, int]
    ) -> Tuple[int, int, int, int]:
        """Redistribute excess to opposite sides"""
        ideal_left, ideal_top, ideal_right, ideal_bottom = ideal_bounds
        left_excess, right_excess, top_excess, bottom_excess = excess
        # When we can't crop from one side, crop MORE from the opposite side
        final_left = ideal_left - right_excess  # Move left boundary further left
        final_right = ideal_right + left_excess  # Move right boundary further right
        final_top = ideal_top - bottom_excess   # Move top boundary further up
        final_bottom = ideal_bottom + top_excess  # Move bottom boundary further down

        return final_left, final_top, final_right, final_bottom

    def _constrain_to_bounds(
        self, left: int, top: int, right: int, bottom: int
    ) -> Tuple[int, int, int, int]:
        """Ensure final boundaries are within image bounds"""
        final_left = max(0, left)
        final_top = max(0, top)
        final_right = min(self.source_width, right)
        final_bottom = min(self.source_height, bottom)

        return final_left, final_top, final_right, final_bottom

    def _validate_crop_area(self, left: int, top: int, right: int, bottom: int) -> None:
        """Validate that we have a valid crop area"""
        if left >= right or top >= bottom:
            raise ValueError(
                f"Unable to create crop with boundaries ({left}, {top}, {right}, {bottom}) "
                f"from image of size {self.source_width}x{self.source_height}. "
                f"Crop area would be invalid."
            )
