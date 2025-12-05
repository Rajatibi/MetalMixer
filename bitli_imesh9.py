"""
bitli_imesh9.py
Initial iMesh9 module for MetalMixer
Provides simple material and mesh mixing utilities for gold/silver/raw materials.
"""

import json
from typing import Dict, Any, List


class Material:
    """Represents a raw material (e.g., gold, silver) with properties."""

    def __init__(self, name: str, properties: Dict[str, float]):
        self.name = name
        self.properties = dict(properties)

    def to_dict(self) -> Dict[str, Any]:
        return {"name": self.name, "properties": self.properties}

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "Material":
        return Material(data["name"], data.get("properties", {}))


class MeshMixer:
    """Simple mixer for combining material properties.

    Notes:
    - Properties are numeric and combined by weighted sum based on 'weight' property if provided.
    - Each material should include a 'weight' property (in grams or a consistent unit). If omitted,
      equal weighting is assumed among materials.
    """

    def __init__(self):
        self.materials: List[Material] = []

    def add_material(self, material: Material) -> None:
        if not isinstance(material, Material):
            raise TypeError("material must be a Material instance")
        self.materials.append(material)

    def mix(self) -> Dict[str, float]:
        if not self.materials:
            return {}

        # Determine total weight
        weights = []
        for m in self.materials:
            w = m.properties.get("weight")
            if w is None:
                weights.append(None)
            else:
                weights.append(float(w))
        if any(w is None for w in weights):
            # If any weight missing, assume equal weights
            total_weights = [1.0 for _ in self.materials]
        else:
            total_weights = weights

        total = sum(total_weights)
        if total == 0:
            # avoid division by zero
            total = len(total_weights)
            total_weights = [1.0 for _ in self.materials]

        combined: Dict[str, float] = {}
        # For each property across materials, compute weighted average (excluding 'weight')
        prop_keys = set()
        for m in self.materials:
            prop_keys.update([k for k in m.properties.keys() if k != "weight"]) 

        for key in prop_keys:
            acc = 0.0
            for idx, m in enumerate(self.materials):
                value = m.properties.get(key)
                if value is None:
                    continue
                acc += float(value) * (total_weights[idx] / total)
            combined[key] = acc

        # Also report total weight
        combined["total_weight"] = total
        return combined

    def info(self) -> Dict[str, Any]:
        return {"materials": [m.to_dict() for m in self.materials]}

    def save_to_file(self, path: str) -> None:
        data = self.info()
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    @staticmethod
    def load_from_file(path: str) -> "MeshMixer":
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        mixer = MeshMixer()
        for m in data.get("materials", []):
            mixer.add_material(Material.from_dict(m))
        return mixer


# Example usage (can be removed or moved to tests)
if __name__ == "__main__":
    m1 = Material("gold", {"purity": 99.9, "weight": 50})
    m2 = Material("silver", {"purity": 98.0, "weight": 30})
    mixer = MeshMixer()
    mixer.add_material(m1)
    mixer.add_material(m2)
    print("Mixed properties:", mixer.mix())
    mixer.save_to_file("mixed.json")
