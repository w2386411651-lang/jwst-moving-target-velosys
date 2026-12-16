"""Offline numerical review. Python 3.10+ standard library only."""
import csv
import hashlib
import math
import statistics as stats
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
C = 299792.458  # km/s
DAY = 86400
STEP = C * DAY * 2**-37  # m/s for a 1,000 s difference


def read(name):
    with (ROOT / "data" / (name + ".csv")).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def check(ok, label):
    if not ok:
        raise ValueError(label)


def unit(a, d):
    a, d = map(math.radians, (float(a), float(d)))
    return math.cos(a)*math.cos(d), math.sin(a)*math.cos(d), math.sin(d)


def dot(x, y):
    return sum(a*b for a, b in zip(x, y))


def fields(row):
    u = unit(row["RA_REF"], row["DEC_REF"])
    v = [float(row["JWST_D"+k]) for k in "XYZ"]
    return u, v


def projections():
    rows = read("exposures")
    check(len(rows) == len({q["file"] for q in rows}) == len({q["DATE-BEG"] for q in rows}) == 68, "deduplication")
    result = []
    for row in rows:
        u, v = fields(row)
        value = float(row["VELOSYS"])
        ref, x = -1000*dot(u, v), -1000*v[0]
        check(math.ulp(float(row["MJD-AVG"])) == 2**-37, "MJD spacing")
        check(round(round(value/STEP)*STEP, 2) == value, "velocity grid")
        result.append((row, value-ref, value-x))
    for kind, n in [("MOVING", 62), ("FIXED", 6)]:
        group = [(abs(r), abs(x)) for a, r, x in result if a["TARGTYPE"] == kind]
        check(len(group) == n, kind)
        sight, axis = zip(*group)
        check((max(axis) < .170 and min(sight) > 380) if kind == "MOVING"
              else (max(sight) < .245 and min(axis) > 512), kind+" projections")
        print(f"{n} {kind}: abs residuals in m/s, reference {min(sight):.6f} to {max(sight):.6f},"
              f" X {min(axis):.6f} to {max(axis):.6f}")
    print(f"68/68 recorded velocities on the {STEP:.10f} m/s grid after decimal rounding")
    return result


def same_exposure(rows):
    by_file = {a["file"]: a for a, _, _ in rows}
    aux = read("aberration")
    errors = []
    for row in aux:
        name = row["file"].replace("_uncal.", "_cal.")
        check(row["VELOSYS"] == by_file[name]["VELOSYS"], name)
        u, velocity = fields(row)
        b = [t/C for t in velocity]
        q, inv = dot(u, b), math.sqrt(1-dot(b, b))
        pred = [(inv*w+t*(1+q/(1+inv)))/(1+q) for w, t in zip(u, b)]
        angle = math.degrees(2*math.asin(math.dist(pred, unit(row["VA_RA"], row["VA_DEC"]))/2))*3600000
        errors.append((abs(float(row["VA_SCALE"])-(1+q)/inv), angle))
    sc, sep = zip(*errors)
    check(len(errors) == 43 and max(sc) < 1e-12 and max(sep) < .001, "aberration")
    print(f"43 simultaneous aberration checks, max scale difference {max(sc):.3g}, max separation {max(sep):.3g} mas")
    time = defaultdict(list)
    for row in read("timing"):
        name = row["file"].replace("_uncal.", "_cal.")
        a = by_file[name]
        t, rec = float(row["mjd_utc"]), float(row["record"])
        if rec > 2400000.5:
            rec -= 2400000.5
        delay = (rec-t)*DAY
        u, v = fields(a)
        dt = (t-float(a["EPH_TIME"]))*DAY
        pos = [float(a["JWST_"+k])+w*dt for k, w in zip("XYZ", v)]
        time[a["TARGTYPE"]].append((abs(delay-69.184-dot(pos, u)/C), abs(delay-69.184-pos[0]/C)))
    for kind in ["MOVING", "FIXED"]:
        ref, x = zip(*time[kind])
        check((len(x) == 176 and max(x) < .000075 and min(ref) > 380) if kind == "MOVING"
              else (len(ref) == 10 and max(ref) < .001 and min(x) > 27), "table timing")
        print(f"{len(ref)} {kind} table records, max abs timing residuals (s), reference {max(ref):.6f}, X {max(x):.6f}")


def offsets():
    rows = read("offsets")
    check(len(rows) == 2, "supplementary sample")
    for row in rows:
        n, v = fields(row)
        u = unit(row["TARG_RA"], row["TARG_DEC"])
        dt = DAY*(float(row["MJD-BEG"])-float(row["EPH_TIME"]))
        r = [float(row["JWST_"+k])+dt*w for k,w in zip("XYZ", v)]
        a, b = [float(row["VELOSYS"])+1000*dot(v,z) for z in (n,u)]
        i, j = [1000*(float(row["BARTDELT"])-69.184-dot(r,z)/C) for z in (n,u)]
        print(f"{row['TARGNAME']} reference/target residuals: {a:+.4f}/{b:+.4f} m/s, {i:+.4f}/{j:+.4f} ms")
        if row["TARGNAME"].startswith("SDSS"):
            check(abs(a-b)>1 and abs(b)<.3 and abs(i-j)<10, "velocity contrast")
        else:
            check(abs(i-j)>10 and abs(j)<1 and abs(a-b)<1, "time contrast")


def spectra():
    peaks = defaultdict(list)
    for row in read("correlations"):
        peaks[row["cid"], float(row["lo"])].append((float(row["shift"]), float(row["corr"])))
    estimates = defaultdict(list)
    for (cid, lo), series in peaks.items():
        series.sort()
        check([k for k, _ in series] == [k*.5 for k in range(-280, 281)], "grid")
        j = max(range(len(series)), key=lambda k: series[k][1])
        check(0 < j < len(series)-1, "peak on grid edge")
        a, b, c = [series[k][1] for k in (j-1, j, j+1)]
        estimates[cid].append(series[j][0]+.25*(a-c)/(a-2*b+c))
    check(len(estimates) == 8 and all(len(v) == 3 for v in estimates.values()), "Europa visits")
    summaries = []
    for row in read("europa"):
        measured = stats.median(estimates[row["cid"]])
        base = measured-float(row["rdot"])-float(row["deldot"])
        summaries.append((row["cid"], base+float(row["velosys"]), base+float(row["vproj"]), base))
    for label, idx, expected in [("stored", 1, .482), ("reference", 2, 16.163), ("omitted", 3, 9.795)]:
        y = [row[idx] for row in summaries]
        check(len(y) == 8 and round(stats.pstdev(y), 3) == expected, label)
        print(f"Europa {label}: mean {stats.mean(y):+.3f}, scatter {stats.pstdev(y):.3f} km/s")
    return summaries


if __name__ == "__main__":
    for line in (ROOT/"SHA256SUMS").read_text(encoding="utf8").splitlines():
        digest, name = line.split("  ", 1)
        check(hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest, name)
    same_exposure(projections())
    offsets()
    spectra()
