"""
Initialization configuration for SARAS data processing
Translated from MATLAB init.m
"""

from pathlib import Path
import numpy as np

# ============================================================================
# PATHS
# ============================================================================

# Get the directory of this script
SCRIPT_DIR = Path(__file__).parent.absolute()
PRG_PATH = SCRIPT_DIR
DAT_PATH = PRG_PATH / ".." / "data"
RES_PATH = PRG_PATH / ".." / "results"

# Create RES path if it doesn't exist
RES_PATH.mkdir(parents=True, exist_ok=True)


# ============================================================================
# CURSOR
# ============================================================================

CURSOR_RADIUS = 10  # radius of cursor (pixels)


# ============================================================================
# SCALING
# ============================================================================

PIXEL_TO_CM = 20 / 798  # conversion factor from pixels to centimeters


# ============================================================================
# PARTICIPANTS
# ============================================================================

# CONTROL GROUP
CONTROL_NB = list(range(1, 20))  # Subjects 1-19
CONTROL_L = [6, 8]  # Control subjects using left hand
CONTROL_R = [x for x in CONTROL_NB if x not in CONTROL_L]  # Using right hand

# PATIENT GROUP
PATIENT_NB = [1, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 16, 20, 21, 22, 23, 25, 29]
PATIENT_R = [3, 4, 6, 7, 10, 12, 13, 16, 20, 25]  # Patient using R hand (Left CVA)
PATIENT_L = [x for x in PATIENT_NB if x not in PATIENT_R]  # Using L hand

# AGED GROUP
AGED_NB = list(range(1, 12)) + [91, 92]  # 1-11, 91-92 (high numbers are experienced persons)
AGED_L = []  # None using left hand
AGED_R = AGED_NB  # All using right hand

# GROUP LABELS
FNAME_GROUP_LABEL = ['ap', 'cp', 'pp']  # 'ap' = aged, 'cp' = control, 'pp' = patient


# ============================================================================
# CONFIG CLASS FOR GLOBAL ACCESS
# ============================================================================

class Config:
    """Global configuration for SARAS processing"""
    
    # Paths
    PRG_PATH = PRG_PATH
    DAT_PATH = DAT_PATH
    RES_PATH = RES_PATH
    
    # Cursor
    CURSOR_RADIUS = CURSOR_RADIUS
    
    # Scaling
    PIXEL_TO_CM = PIXEL_TO_CM
    
    # Participants by group
    CONTROL_NB = CONTROL_NB
    CONTROL_L = CONTROL_L
    CONTROL_R = CONTROL_R
    
    PATIENT_NB = PATIENT_NB
    PATIENT_R = PATIENT_R
    PATIENT_L = PATIENT_L
    
    AGED_NB = AGED_NB
    AGED_L = AGED_L
    AGED_R = AGED_R
    
    # Group labels
    FNAME_GROUP_LABEL = FNAME_GROUP_LABEL

    # PROTOCOL 
    ORI = ['W', 'NW', 'N', 'NE', 'E']
    DIR = ['outward', 'inward']
    ID = ['ID1', 'ID2', 'ID3']
    REP = ['R1', 'R2', 'R3']


    @classmethod
    def get_hand_groups(cls, group):
        """Get left/right hand groups for a given group code"""
        if group == 'ap':
            return cls.AGED_L, cls.AGED_R, cls.AGED_NB
        elif group == 'cp':
            return cls.CONTROL_L, cls.CONTROL_R, cls.CONTROL_NB
        elif group == 'pp':
            return cls.PATIENT_L, cls.PATIENT_R, cls.PATIENT_NB
        else:
            raise ValueError(f"Unknown group: {group}")
    
    @classmethod
    def get_group_name(cls, group_code):
        """Get full group name from code"""
        names = {'ap': 'Aged', 'cp': 'Control', 'pp': 'Patient'}
        return names.get(group_code, 'Unknown')


# Print configuration on import
if __name__ == "__main__":
    print("SARAS Configuration")
    print("=" * 60)
    print(f"\nPaths:")
    print(f"  PRG_PATH:  {Config.PRG_PATH}")
    print(f"  DAT_PATH:  {Config.DAT_PATH}")
    print(f"  RES_PATH:  {Config.RES_PATH}")
    
    print(f"\nCursor:")
    print(f"  CURSOR_RADIUS: {Config.CURSOR_RADIUS} pixels")
    
    print(f"\nScaling:")
    print(f"  PIXEL_TO_CM: {Config.PIXEL_TO_CM:.6f}")
    
    print(f"\nControl Group (cp):")
    print(f"  Total: {len(Config.CONTROL_NB)} subjects")
    print(f"  Left hand: {Config.CONTROL_L}")
    print(f"  Right hand: {len(Config.CONTROL_R)} subjects")
    
    print(f"\nPatient Group (pp):")
    print(f"  Total: {len(Config.PATIENT_NB)} subjects")
    print(f"  Left hand: {Config.PATIENT_L}")
    print(f"  Right hand: {Config.PATIENT_R}")
    
    print(f"\nAged Group (ap):")
    print(f"  Total: {len(Config.AGED_NB)} subjects")
    print(f"  Left hand: {Config.AGED_L}")
    print(f"  Right hand: {len(Config.AGED_R)} subjects")

