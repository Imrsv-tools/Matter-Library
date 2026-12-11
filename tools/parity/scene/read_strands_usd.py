"""A head and a hairstyle from USD files, as one .npz in the rig's space (Phase32).

Run by ``strands.py`` under the USD toolchain's Python (``pxr``), never by hand:

    python read_strands_usd.py <head.usd> <hair.usd> <out.npz>

Every mesh of the head becomes ``P_<prim>`` (points), ``C_<prim>`` (face vertex counts) and
``I_<prim>`` (indices); every ``BasisCurves`` of the hair joins ``H_p`` (points, root to tip), ``H_w``
(each point's diameter) and ``H_c`` (points a hair). Metres, Y up, whatever the stages say they are.
"""
import sys

import numpy as np
from pxr import Usd, UsdGeom


def stage(path):
    s = Usd.Stage.Open(path)
    k, up = UsdGeom.GetStageMetersPerUnit(s), UsdGeom.GetStageUpAxis(s)

    def rig(prim, pts):
        X = np.array(UsdGeom.Xformable(prim).ComputeLocalToWorldTransform(Usd.TimeCode.Default()))
        p = (np.c_[np.asarray(pts, float), np.ones(len(pts))] @ X)[:, :3] * k
        return np.c_[p[:, 0], p[:, 2], -p[:, 1]] if up == UsdGeom.Tokens.z else p
    return s, k, rig


def main(head, hair, out):
    d = {}
    s, _, rig = stage(head)
    for prim in s.Traverse():
        if prim.IsA(UsdGeom.Mesh):
            m, n = UsdGeom.Mesh(prim), prim.GetName()
            d[f"P_{n}"] = rig(prim, m.GetPointsAttr().Get())
            d[f"C_{n}"] = np.asarray(m.GetFaceVertexCountsAttr().Get())
            d[f"I_{n}"] = np.asarray(m.GetFaceVertexIndicesAttr().Get())
    s, k, rig = stage(hair)
    P, W, C = [], [], []
    for prim in s.Traverse():
        if not prim.IsA(UsdGeom.BasisCurves):
            continue
        g = UsdGeom.BasisCurves(prim)
        if g.GetWidthsInterpolation() != UsdGeom.Tokens.vertex:
            raise SystemExit(f"{prim.GetPath()}: widths are {g.GetWidthsInterpolation()}; one a point is read")
        P.append(rig(prim, g.GetPointsAttr().Get()))
        W.append(np.asarray(g.GetWidthsAttr().Get(), float) * k)
        C.append(np.asarray(g.GetCurveVertexCountsAttr().Get()))
    if not P:
        raise SystemExit(f"{hair}: no BasisCurves")
    d.update(H_p=np.concatenate(P), H_w=np.concatenate(W), H_c=np.concatenate(C))
    np.savez(out, **d)


main(*sys.argv[1:])
