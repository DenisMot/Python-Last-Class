# get_pointing.py
"""
Get all information about one pointing movement from SARAS data
"""

import numpy as np
from init_saras import Config


def get_pointing(trial_data: dict, pointing_number: int) -> dict:
    """
    Get all information about one pointing movement in DATA
    
    Args:
        trial_data (dict): Data dictionary obtained from read_saras()
        pointing_number (int): Number of the pointing (1-indexed, but converted to 0-indexed internally)

    Returns:
        dict: A dictionary with comprehensive pointing information:
            - Trajectory: T, X, Y, I (InTarget), V (velocity), V_raw
            - Target: X, Y, r (target to reach)
            - PreviousTarget: X, Y, r (start target)
            - Fitts: D (distance), W (tolerance), ID, ID_Shannon
            - Protocol: Hand, GROUP, SUBJ, TRIAL, ORI, DIR, ID, REP, Angle
            - Number: pointing number
    
    Raises:
        ValueError: If pointing number exceeds the number of pointings
    """
    
    # Convert from 1-indexed to 0-indexed
    nb_index = pointing_number - 1
    
    # Validate input
    if pointing_number > trial_data['NbPointing'] or pointing_number < 1:
        raise ValueError(f'Pointing {pointing_number} does not exist (valid range: 1 to {trial_data["NbPointing"]})')
    
    # Get indices for this pointing movement
    i_pointing_beg = trial_data['iNewTarget'][nb_index]      # Beginning of pointing
    i_pointing_end = trial_data['iNewTarget'][nb_index + 1]  # End of pointing
    i_pointing_zone = slice(i_pointing_beg + 1, i_pointing_end + 1)  # Zone of pointing
    
    # Extract trajectory data
    t = trial_data['Time'][i_pointing_zone]
    x = trial_data['X_Cursor'][i_pointing_zone]
    y = trial_data['Y_Cursor'][i_pointing_zone]
    i = trial_data['InTarget'][i_pointing_zone]
    
    # Handle velocity data (optional)
    v = None
    v_raw = None
    
    if 'TgVel' in trial_data:
        v = trial_data['TgVel'][i_pointing_zone]
        v_raw = v.copy()  # Default: raw = filtered
        
        # If we have separately filtered and raw versions
        if 'LowPassFiltered' in trial_data and trial_data['LowPassFiltered']:
            if 'TgVel_raw' in trial_data:
                v_raw = trial_data['TgVel_raw'][i_pointing_zone]
    
    # Target to reach
    target = {
        'X': trial_data['X_Target'][i_pointing_end],
        'Y': trial_data['Y_Target'][i_pointing_end],
        'r': trial_data['r_Target'][i_pointing_end]
    }
    
    # Start target (previous one)
    start = {
        'X': trial_data['X_Target'][i_pointing_beg],
        'Y': trial_data['Y_Target'][i_pointing_beg],
        'r': trial_data['r_Target'][i_pointing_beg]
    }
    
    # Fitts task information: Distance
    delta_x = target['X'] - start['X']
    delta_y = target['Y'] - start['Y']
    d = np.sqrt(delta_x * delta_x + delta_y * delta_y)
    
    # Fitts task information: Tolerance
    r = target['r'] - Config.CURSOR_RADIUS + 0.5  # Adjusted for cursor radius and tolerance
    w = 2.0 * r  # Tolerance width
    
    # Fitts task information: ID (Fitts ID)
    id_fitts = np.log2(2 * d / w)  # log2(2D/W)
    
    # Shannon ID
    id_shannon = np.log2(d / w + 1)
    
    # Build the result dictionary
    p = {
        'Trajectory': {
            'T': t,
            'X': x,
            'Y': y,
            'I': i,  # InTarget flag
            'V': v,  # Velocity (filtered)
            'V_raw': v_raw  # Velocity (raw)
        },
        'Target': target,
        'PreviousTarget': start,
        'Fitts': {
            'D': d,              # Distance
            'W': w,              # Tolerance (window)
            'ID': id_fitts,      # Fitts ID
            'ID_Shannon': id_shannon  # Shannon ID
        },
        'Protocol': {
            'Hand': trial_data['Protocol']['Hand'],
            'GROUP': trial_data['Protocol']['GROUP'],
            'GROUP_NAME': trial_data['Protocol'].get('GROUP_NAME', ''),
            'SUBJ': trial_data['Protocol']['SUBJ'],
            'TRIAL': trial_data['Protocol']['TRIAL'],
            'ORI': trial_data['Protocol']['ORI'][nb_index],
            'DIR': trial_data['Protocol']['DIR'][nb_index],
            'ID': trial_data['Protocol']['ID'][nb_index],
            'REP': trial_data['Protocol']['REP'][nb_index],
            'Angle': trial_data['Protocol']['Angle'][nb_index]
        },
        'Number': pointing_number
    }
    
    return p


# ============================================================================
# HELPER FUNCTIONS FOR ANALYSIS
# ============================================================================

def get_all_pointings(m):
    """
    Extract all pointing movements from data
    
    Args:
        m (dict): Data dictionary from read_saras()
    
    Returns:
        list: List of pointing dictionaries for each movement
    """
    pointings = []
    for nb in range(1, m['NbPointing'] + 1):
        pointings.append(get_pointing(m, nb))
    return pointings


def filter_pointings_by_condition(pointings, condition_dict):
    """
    Filter pointings by protocol condition
    
    Args:
        pointings (list): List of pointing dictionaries
        condition_dict (dict): Dictionary with filter criteria
            Examples:
                {'ORI': 'N'}           # Only North orientation
                {'DIR': 'outward'}     # Only outward direction
                {'ID': 'ID1'}          # Only ID1
                {'ORI': 'N', 'DIR': 'outward'}  # Multiple conditions
    
    Returns:
        list: Filtered list of pointings matching all conditions
    """
    filtered = []
    
    for p in pointings:
        match = True
        for key, value in condition_dict.items():
            if key in p['Protocol']:
                if p['Protocol'][key] != value:
                    match = False
                    break
        
        if match:
            filtered.append(p)
    
    return filtered


def compute_aggregate_metrics(pointings):
    """
    Compute aggregate statistics for a list of pointings
    
    Args:
        pointings (list): List of pointing dictionaries
    
    Returns:
        dict: Dictionary with aggregate statistics
    """
    
    if not pointings:
        return {}
    
    # Collect movement times
    times = [len(p['Trajectory']['T']) for p in pointings]
    durations = [p['Trajectory']['T'][-1] - p['Trajectory']['T'][0] 
                 for p in pointings]
    distances = [p['Fitts']['D'] for p in pointings]
    ids = [p['Fitts']['ID'] for p in pointings]
    
    metrics = {
        'count': len(pointings),
        'mean_duration': np.mean(durations),
        'std_duration': np.std(durations),
        'min_duration': np.min(durations),
        'max_duration': np.max(durations),
        'mean_distance': np.mean(distances),
        'std_distance': np.std(distances),
        'mean_id': np.mean(ids),
        'std_id': np.std(ids),
        'mean_samples': np.mean(times)
    }
    
    return metrics