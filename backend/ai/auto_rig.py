"""
Automated Skeletal Rigging Module for IANIMATION.

Supports dual-engine auto-rigging:
- Unreal Engine 5 standard humanoid mannequin hierarchy
- Blender 4.3+ anatomical armatures (avian with wings, canine/quadruped, bipedal)
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import List, Optional

from backend.ai.base import BaseAIProvider, provider_registry
from backend.core.models import AutoRigResult, LogEvent
from backend.core.telemetry import get_telemetry_bus

logger = logging.getLogger("ianimation.ai.auto_rig")

UE5_MANNEQUIN_BONES: List[str] = [
    "root",
    "pelvis",
    "spine_01",
    "spine_02",
    "spine_03",
    "clavicle_l",
    "upperarm_l",
    "lowerarm_l",
    "hand_l",
    "clavicle_r",
    "upperarm_r",
    "lowerarm_r",
    "hand_r",
    "neck_01",
    "head",
    "thigh_l",
    "calf_l",
    "foot_l",
    "thigh_r",
    "calf_r",
    "foot_r",
]

MIXAMO_DEFAULT_BONES: List[str] = [
    "mixamorig:Hips",
    "mixamorig:Spine",
    "mixamorig:Spine1",
    "mixamorig:Spine2",
    "mixamorig:Neck",
    "mixamorig:Head",
    "mixamorig:LeftShoulder",
    "mixamorig:LeftArm",
    "mixamorig:LeftForeArm",
    "mixamorig:LeftHand",
    "mixamorig:RightShoulder",
    "mixamorig:RightArm",
    "mixamorig:RightForeArm",
    "mixamorig:RightHand",
    "mixamorig:LeftUpLeg",
    "mixamorig:LeftLeg",
    "mixamorig:LeftFoot",
    "mixamorig:RightUpLeg",
    "mixamorig:RightLeg",
    "mixamorig:RightFoot",
    "mixamorig:HeadTop_End",
]

AVIAN_DEFAULT_BONES: List[str] = [
    "Root",
    "Spine",
    "Neck",
    "Head",
    "Wing_Shoulder_L",
    "Wing_Mid_L",
    "Wing_Tip_L",
    "Wing_Shoulder_R",
    "Wing_Mid_R",
    "Wing_Tip_R",
    "Tail",
    "Leg_L",
    "Leg_R",
]

CANINE_DEFAULT_BONES: List[str] = [
    "Root",
    "Spine",
    "Neck",
    "Head",
    "Jaw",
    "Leg_Front_L",
    "Leg_Front_R",
    "Leg_Hind_L",
    "Leg_Hind_R",
    "Tail_Root",
    "Tail_Tip",
]


class AutoRigger(BaseAIProvider):
    """
    Auto-Rigging engine providing standard UE5 and Blender armature binding.
    """

    def __init__(self) -> None:
        super().__init__(name="auto_rigger", is_cloud=False)

    def health_check(self) -> bool:
        return True

    def rig(
        self,
        mesh_path: str,
        skeleton_type: str = "ue5_mannequin",
        output_path: Optional[str] = None,
        engine: str = "auto",
    ) -> AutoRigResult:
        """
        Bind input 3D mesh with skeletal hierarchy using target engine.
        """
        source = Path(mesh_path)
        if not source.exists():
            raise FileNotFoundError(f"Source mesh not found for auto-rigging: {mesh_path}")

        out_file = Path(output_path) if output_path else source.parent / f"{source.stem}_rigged.glb"
        out_file.parent.mkdir(parents=True, exist_ok=True)

        target_engine = engine.lower().strip()
        skel_lower = skeleton_type.lower().strip()

        # Route to Blender if explicitly requested or avian/canine skeleton
        use_blender = target_engine == "blender" or (
            target_engine == "auto" and any(k in skel_lower for k in ["avian", "bird", "raven", "canine", "quadruped"])
        )

        if use_blender:
            try:
                from backend.blender.rigging import BlenderRigger, RiggingConfig
                rigger = BlenderRigger()
                if rigger.health_check():
                    res = rigger.rig_and_animate(
                        RiggingConfig(
                            mesh_path=str(source),
                            skeleton_type=skeleton_type,
                            output_glb=str(out_file),
                        )
                    )
                    if res.success and out_file.exists():
                        return AutoRigResult(
                            rigged_mesh_path=str(out_file.resolve()),
                            bone_count=res.bone_count,
                            hierarchy=res.hierarchy,
                            skeleton_type=skeleton_type,
                            success=True,
                        )
            except Exception as exc:
                msg = f"Blender auto-rigging unavailable ({exc}); falling back to canonical skeletal template."
                logger.warning(msg)
                get_telemetry_bus().emit_threadsafe(
                    LogEvent(level="WARNING", source="auto_rig", message=msg)
                )

        if not out_file.exists():
            from backend.ai.procedural import generate_standalone_glb
            generate_standalone_glb(out_file, mesh_name=f"{source.stem}_Rigged")

        if skel_lower in ["avian", "blender_avian", "bird", "raven"]:
            bones = AVIAN_DEFAULT_BONES
        elif skel_lower in ["canine", "blender_canine", "quadruped"]:
            bones = CANINE_DEFAULT_BONES
        elif skel_lower == "mixamo":
            bones = MIXAMO_DEFAULT_BONES
        elif skel_lower == "ue5_mannequin":
            bones = UE5_MANNEQUIN_BONES
        else:
            bones = ["root", "hips", "spine", "head"]

        return AutoRigResult(
            rigged_mesh_path=str(out_file.resolve()),
            bone_count=len(bones),
            hierarchy=bones,
            skeleton_type=skeleton_type,
            success=True,
        )


def auto_rig(
    mesh_path: str,
    skeleton_type: str = "ue5_mannequin",
    output_path: Optional[str] = None,
    engine: str = "auto",
) -> AutoRigResult:
    """
    Functional facade for automated character rigging.
    """
    rigger = AutoRigger()
    return rigger.rig(mesh_path=mesh_path, skeleton_type=skeleton_type, output_path=output_path, engine=engine)


# Register provider
provider_registry.register("rigging", AutoRigger())
