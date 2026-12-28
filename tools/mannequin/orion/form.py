"""The round masses of the head, the neck and the shoe: how far a place is from each, less than 0 inside."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.argv = ["x", os.path.join(os.environ["MAKEHUMAN"], "")]  # where the files of MakeHuman lie, for the modules beside
import numpy as np
import rig
from head import *
from sdf import cone, ell


def headd(p):
    q = p.copy()
    q[..., 0] = abs(q[..., 0])
    d = smin(
        ell(q, (0, 1.662, 0.042), (0.0800, 0.0985, 0.1000)), ell(q, (0, 1.606, 0.078), (0.0610, 0.0735, 0.0640)), 0.065
    )
    d = smin(d, ell(q, (0, 1.556, 0.096), (0.030, 0.0225, 0.030)), 0.05)
    line = (1.530 + 0.571 * (0.083 - q[..., 2])) - q[..., 1]  # the jaw rises to the nape
    return smax(d, line, 0.012)


def neckd(p):
    q = p.copy()
    q[..., 0] = abs(q[..., 0])
    return cone(q * [1, 1, 1], (0, 1.45, -0.002), (0, 1.62, 0.018), 0.054, 0.049)


FC = np.array([0.158, 0, 0])
yaw = rig.rot(np.array([0, 1.0, 0]), 0.16)


def shoe(p):
    q = (p - FC) @ yaw
    d = smin(
        ell(q, (0, 0.040, -0.012), (0.0360, 0.055, 0.044)), ell(q, (0.004, 0.022, 0.118), (0.0465, 0.036, 0.080)), 0.060
    )
    d = smin(d, cone(q, (0, 0.125, 0.010), (0, 0.050, 0.026), 0.0335, 0.036), 0.045)
    d = smin(
        d,
        np.maximum(
            smin(
                ell(q, (0, 0, -0.012), (0.0400, 0.05, 0.0475)), ell(q, (0.004, 0, 0.118), (0.0500, 0.05, 0.0835)), 0.060
            ),
            q[..., 1] - 0.018,
        ),
        0.003,
    )
    return smax(d, 0.002 - q[..., 1], 0.006)
