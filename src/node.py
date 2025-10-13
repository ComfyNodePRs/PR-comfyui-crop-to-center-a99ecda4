""" ComfyUI custom node for center-based image cropping """
from typing import Tuple
import torch
import numpy as np
from PIL import Image

try:
    from crop import Crop
except ImportError:
    from .crop import Crop


class CropToCenter:
    """
    Custom ComfyUI node that crops an image to a specified size from a center point
    with optional offset, removing equal amounts from all sides
    """

    @classmethod
    def INPUT_TYPES(cls) -> dict:
        """Define input types for ComfyUI node"""
        return {
            "required": {
                "image": ("IMAGE",),
                "target_width": (
                    "INT",
                    {"default": 512, "min": 1, "max": 8192, "step": 1}
                ),
                "target_height": (
                    "INT",
                    {"default": 512, "min": 1, "max": 8192, "step": 1}
                ),
                "center_offset_x": (
                    "INT",
                    {"default": 0, "min": -4096, "max": 4096, "step": 1}
                ),
                "center_offset_y": (
                    "INT",
                    {"default": 0, "min": -4096, "max": 4096, "step": 1}
                ),
            }
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("cropped_image",)
    FUNCTION = "crop_to_center"
    CATEGORY = "image/transform"

    def crop_to_center(  # pylint: disable=too-many-arguments
        self,
        image: torch.Tensor,
        target_width: int,
        target_height: int,
        center_offset_x: int,
        center_offset_y: int
    ) -> Tuple[torch.Tensor]:
        """
        Crops the image to target dimensions from a center point with offset
        """
        # Convert ComfyUI tensor to PIL Image
        pil_image = self._tensor_to_pil(image)
        source_width, source_height = pil_image.size

        # Calculate crop boundaries using pure calculation logic
        crop_calculator = Crop(source_width, source_height)
        bounds = crop_calculator.calculate_bounds(
            target_width, target_height,
            center_offset_x, center_offset_y
        )

        # Perform the crop
        cropped_image = pil_image.crop((bounds.left, bounds.top, bounds.right, bounds.bottom))

        # Convert back to ComfyUI tensor
        cropped_tensor = self._pil_to_tensor(cropped_image)

        return (cropped_tensor,)

    def _tensor_to_pil(self, tensor: torch.Tensor) -> Image.Image:
        """ Convert ComfyUI IMAGE tensor to PIL Image """
        # Convert from (B,H,W,C) to (H,W,C) and clamp to [0,1]
        image_tensor = torch.clamp(tensor[0], 0, 1)
        # Convert to numpy and scale to [0,255]
        image_array = (image_tensor.cpu().numpy() * 255).astype(np.uint8)
        return Image.fromarray(image_array, 'RGB')

    def _pil_to_tensor(self, pil_image: Image.Image) -> torch.Tensor:
        """ Convert PIL Image to ComfyUI IMAGE tensor """
        # Convert to numpy array and normalize to [0,1]
        image_array = np.array(pil_image).astype(np.float32) / 255.0
        # Convert to tensor and add batch dimension
        tensor = torch.from_numpy(image_array).unsqueeze(0)
        return tensor


# Node registration
NODE_CLASS_MAPPINGS = {
    "CropToCenter": CropToCenter
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "CropToCenter": "Crop To Center"
}
