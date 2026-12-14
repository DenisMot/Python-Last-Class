# read_saras.py
"""
Read SARAS data files
Translated from MATLAB ReadSARAS.m
"""

import numpy as np
from pathlib import Path
from init_saras import Config


def add_pointing_analysis(data, group, subj_nb, trial_nb):
    """Add protocol and per-pointing geometry to a trial dictionary."""
    left_hand, _, _ = Config.get_hand_groups(group)

    if subj_nb in left_hand:
        hand = "L"
        orientations = ["E", "NE", "N", "NW", "W"]
        data["X_Target"] = -data["X_Target"]
        data["X_Cursor"] = -data["X_Cursor"]
    else:
        hand = "R"
        orientations = ["W", "NW", "N", "NE", "E"]

    switches = data["iNewTarget"]
    target_indices = switches[1:]

    protocol = {
        "GROUP": group,
        "GROUP_NAME": Config.get_group_name(group),
        "SUBJ": f"S{subj_nb:02d}",
        "TRIAL": f"T{trial_nb:02d}",
        "Hand": hand,
        "DIR": [],
        "ORI": [],
        "ID": [],
        "REP": [],
        "Angle": [],
        "Target": {
            "X": data["X_Target"][target_indices],
            "Y": data["Y_Target"][target_indices],
            "r": data["r_Target"][target_indices],
        },
    }

    pointings = []

    for i in range(data["NbPointing"]):
        prev_idx = switches[i]
        next_idx = switches[i + 1]

        start = (data["X_Target"][prev_idx], data["Y_Target"][prev_idx])
        end = (data["X_Target"][next_idx], data["Y_Target"][next_idx])

        dx = end[0] - start[0]
        dy = end[1] - start[1]
        distance = np.hypot(dx, dy)

        radius = data["r_Target"][next_idx] - Config.CURSOR_RADIUS + 0.5
        width = 2.0 * radius
        if width <= 0 or distance <= 0:
            raise ValueError(f"Invalid target geometry for pointing {i + 1}.")

        id_fitts = np.log2(2 * distance / width)
        angle = np.degrees(np.arctan2(dy, dx))

        condition = {
            "DIR": Config.DIR[i % 2],
            "ORI": orientations[(i // 2) % 5],
            "ID": Config.ID[(i // 10) % 3],
            "REP": Config.REP[(i // 30) % 3],
            "Angle": f"A{angle:+04.0f}",
        }

        for key, value in condition.items():
            protocol[key].append(value)

        pointings.append({
            "Number": i + 1,
            "Start": start,
            "End": end,
            "D": distance,
            "W": width,
            "ID": id_fitts,
            "Protocol": condition,
        })

    data["Protocol"] = protocol
    data["Pointing"] = pointings


def read_saras(group, subj_nb, trial_nb):
    """
    Read a SARAS data file
    
    Args:
        group (str): The group label ('ap', 'cp', 'pp')
            - 'ap': Aged
            - 'cp': Control
            - 'pp': Patient
        subj_nb (int): Subject number
        trial_nb (int): Trial number (1 or 2)
    
    Returns:
        dict: A dictionary with fields:
            - Time: time in seconds
            - X_Cursor, Y_Cursor: cursor position (pixels)
            - InTarget: cursor inside target (boolean)
            - X_Target, Y_Target: target position (pixels)
            - r_Target: target radius (pixels)
            - iNewTarget: indices of target switches
            - SamplingPeriod: median sampling period
            - NbPointing: number of pointing movements
            - Protocol: dictionary with protocol information
    """
    
    # Check input arguments
    if group not in Config.FNAME_GROUP_LABEL:
        raise ValueError(f'Group label should be one of: {Config.FNAME_GROUP_LABEL}')
    if trial_nb < 1 or trial_nb > 3:
        raise ValueError('Trial should be one of: 1, 2, 3.')
    
    # Import data from text file
    fname = f"{group}{subj_nb:02.0f}-{trial_nb:1.0f}.csv"
    fullname = Config.DAT_PATH / fname
    
    if not fullname.exists():
        raise FileNotFoundError(f"Data file not found: {fullname}")
    
    data = np.loadtxt(fullname)
    
    # Get rid of useless data
    # Keep data from entering first target (1 s prior to switch)
    in_target = data[:, 6]  # In target flag (0-indexed)
    beg = np.argmax(in_target)  # First index where InTarget is true
    
    data = data[beg:, :]
    
    # Rename data with more explicit names
    time = data[:, 2]
    time = (time - time[0]) / 1000  # Time in seconds
    
    x_cursor = data[:, 0]
    y_cursor = data[:, 1]

    # low pass the cursor positions to remove noise, using a simple moving average
    window_size = 3  # about 5 Hz cutoff frequency  @ sampling = 33.3 Hz)
    if len(x_cursor) >= window_size:
        kernel = np.ones(window_size) / window_size
        x_cursor = np.convolve(np.pad(x_cursor, 1, mode="edge"), kernel, mode="valid")
        y_cursor = np.convolve(np.pad(y_cursor, 1, mode="edge"), kernel, mode="valid")
    
    x_target = data[:, 3]  # Position in x of target (pixels)
    y_target = data[:, 4]  # Position in y of target (pixels)
    in_target = data[:, 6]  # In target flag
    r_target = data[:, 5]  # Radius of target
    
    # Origin must be bottom left for plots
    # Origin was top left for the display on screen app 
    y_target = -y_target
    y_cursor = -y_cursor


    # Define the series of pointing, based on target switch
    dx_t = np.abs(np.diff(x_target))
    dy_t = np.abs(np.diff(y_target))
    i_new_target = np.where((dx_t > 2) | (dy_t > 2))[0]
    i_new_target = np.append(i_new_target, len(dx_t))  # Last "new target" = end of record
    nb_pointing = len(i_new_target) - 1

    # Most robust guess of sampling (supposed constant)
    sampling_period = np.median(np.diff(time))

    result = {
        'filename': fname,
        'SamplingPeriod': sampling_period,
        'NbPointing': nb_pointing,
        'iNewTarget': i_new_target,
        'Time': time,
        'X_Cursor': x_cursor,
        'Y_Cursor': y_cursor,
        'InTarget': in_target,
        'X_Target': x_target,
        'Y_Target': y_target,
        'r_Target': r_target
    }

    add_pointing_analysis(result, group, subj_nb, trial_nb)
    return result


def print_read_saras(data):
    """Print the contents of a SARAS data dictionary."""
    print(f"Sampling period: {data['SamplingPeriod']:.3f} s")
    print(f"Filename: {data['filename']}")
    print("Protocol:")
    protocol = data.get("Protocol", {})
    for key in ["GROUP", "GROUP_NAME", "SUBJ", "TRIAL", "Hand"]:
        print(f"  {key}: {protocol.get(key, '')}")
    for key in ["DIR", "ORI", "ID", "REP"]:
        values = protocol.get(key, [])
        unique_values = np.unique(values)
        print(f"  {key}: {', '.join(unique_values)}")
    print(f"Number of pointings: {data['NbPointing']}")
    for pointing in data.get("Pointing", []):
        condition = pointing["Protocol"]
        print(
            f"{pointing['Number']:3d}: "
            f"({pointing['Start'][0]:5.0f}, {pointing['Start'][1]:5.0f}) -> "
            f"({pointing['End'][0]:5.0f}, {pointing['End'][1]:5.0f}), "
            f"D={pointing['D']:5.0f}, W={pointing['W']:3.0f}, "
            f"ID={pointing['ID']:5.2f}, "
            f"( {condition['DIR']:<8s}, {condition['ORI']:<3s}, "
            f"{condition['ID']:<5s}, {condition['REP']:<3s})"
        )

if __name__ == "__main__":
    
    print(f"Read data for group cp, subject 1, trial 1.")
    data = read_saras("cp", 1, 1)
    print_read_saras(data)
