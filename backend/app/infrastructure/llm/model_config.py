from typing import Dict, Any, Optional

class ModelSpecificConfig:
    """Configuration for model-specific parameter adjustments."""
    
    def __init__(self):
        # Define model-specific overrides
        self.model_overrides = {
            "gpt-4": {
                "max_temperature": 1.0,
                "max_tokens": 4096
            },
            "gpt-3.5-turbo": {
                "max_temperature": 2.0,
                "max_tokens": 4096
            },
            "claude-3": {
                "max_temperature": 1.0,
                "max_tokens": 4000
            },
            "gpt-5-mini-2025-08-07": {
                "max_temperature": 1.0,
                "max_tokens": 4096
            },
            "gpt-5-nano-2025-08-07": {
                "max_temperature": 1.0,
                "max_tokens": 4096
            },
            "omni-moderation-2024-09-26": {
                "max_temperature": 1.0,
                "max_tokens": 4096
            }
        }
    
    def get_model_overrides(self, model_name: str) -> Optional[Dict[str, Any]]:
        """Get overrides for a specific model."""
        return self.model_overrides.get(model_name)
    
    def apply_temperature_override(self, model_name: str, temperature: float) -> float:
        """Apply temperature constraints for a model."""
        overrides = self.get_model_overrides(model_name)
        if overrides and "max_temperature" in overrides:
            max_temp = overrides["max_temperature"]
            return min(temperature, max_temp)
        return temperature
    
    def apply_max_tokens_override(self, model_name: str, max_tokens: int) -> int:
        """Apply max_tokens constraints for a model."""
        overrides = self.get_model_overrides(model_name)
        if overrides and "max_tokens" in overrides:
            max_allowed = overrides["max_tokens"]
            return min(max_tokens, max_allowed)
        return max_tokens