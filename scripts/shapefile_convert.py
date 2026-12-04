"""Convert the ETRS89-LAEA Europe 1900 shapefile to simplified WGS84 GeoJSON JS.

Uses only the Python standard library so the generated historical layer can be
checked into the static qgis2web/GitHub Pages site without runtime dependencies.
"""

from __future__ import annotations

import json
import math
import struct
from pathlib import Path


SOURCE = Path(r"D:\Doc\Università\UNITO\INWOOD\GIS\Historical Basemaps\Europe_1900-2003\01 Europe Main\EU_1900_rect.shp")
OUTPUT = Path(r"C:\Users\vcola\Documents\Codex\2026-07-15\st\outputs\inwood_workers_updated\data\Europe_1900.js")
TOLERANCE_METRES = 5500.0


def read_dbf(path: Path) -> list[dict[str, object]]:
    raw = path.read_bytes()
    count = struct.unpack_from("<I", raw, 4)[0]
    header_len = struct.unpack_from("<H", raw, 8)[0]
    record_len = struct.unpack_from("<H", raw, 10)[0]
    fields = []
    offset = 32
    while raw[offset] != 0x0D:
        name = raw[offset : offset + 11].split(b"\0", 1)[0].decode("ascii", "replace")
        field_type = chr(raw[offset + 11])
        length = raw[offset + 16]
        decimal = raw[offset + 17]
        fields.append((name, field_type, length, decimal))
        offset += 32
    rows = []
    for i in range(count):
        start = header_len + i * record_len
        record = raw[start : start + record_len]
        if not record or record[0:1] == b"*":
            rows.append({})
            continue
        pos = 1
        row: dict[str, object] = {}
        for name, field_type, length, decimal in fields:
            value = record[pos : pos + length].decode("utf-8", "replace").strip()
            pos += length
            if not value:
                row[name] = None
            elif field_type in "NF":
                try:
                    row[name] = float(value) if decimal else int(value)
                except ValueError:
                    row[name] = value
            else:
                row[name] = value
        rows.append(row)
    return rows


def read_polygon_shapes(path: Path) -> list[list[list[tuple[float, float]]]]:
    raw = path.read_bytes()
    shapes = []
    offset = 100
    while offset + 8 <= len(raw):
        _, content_words = struct.unpack_from(">2i", raw, offset)
        content_start = offset + 8
        content_end = content_start + content_words * 2
        shape_type = struct.unpack_from("<i", raw, content_start)[0]
        if shape_type == 0:
            shapes.append([])
        elif shape_type in (5, 15, 25):
            num_parts, num_points = struct.unpack_from("<2i", raw, content_start + 36)
            parts = list(struct.unpack_from(f"<{num_parts}i", raw, content_start + 44))
            points_start = content_start + 44 + 4 * num_parts
            points = [struct.unpack_from("<2d", raw, points_start + i * 16) for i in range(num_points)]
            parts.append(num_points)
            shapes.append([points[parts[i] : parts[i + 1]] for i in range(num_parts)])
        else:
            raise ValueError(f"Unsupported shapefile geometry type: {shape_type}")
        offset = content_end
    return shapes


def perpendicular_distance(point, start, end):
    x, y = point
    x1, y1 = start
    x2, y2 = end
    if start == end:
        return math.hypot(x - x1, y - y1)
    return abs((y2 - y1) * x - (x2 - x1) * y + x2 * y1 - y2 * x1) / math.hypot(y2 - y1, x2 - x1)


def simplify_open(points, tolerance):
    if len(points) <= 2:
        return points
    start, end = points[0], points[-1]
    max_distance = 0.0
    index = 0
    for i in range(1, len(points) - 1):
        distance = perpendicular_distance(points[i], start, end)
        if distance > max_distance:
            index, max_distance = i, distance
    if max_distance > tolerance:
        left = simplify_open(points[: index + 1], tolerance)
        right = simplify_open(points[index:], tolerance)
        return left[:-1] + right
    return [start, end]


def simplify_ring(ring, tolerance):
    if len(ring) < 5:
        return ring
    points = ring[:-1] if ring[0] == ring[-1] else ring[:]
    # Rotate the ring so the simplification baseline spans two distant vertices.
    anchor = min(range(len(points)), key=lambda i: (points[i][0], points[i][1]))
    rotated = points[anchor:] + points[:anchor] + [points[anchor]]
    simplified = simplify_open(rotated, tolerance)
    if len(simplified) < 4:
        simplified = rotated[:3] + [rotated[0]]
    if simplified[0] != simplified[-1]:
        simplified.append(simplified[0])
    return simplified


# Inverse EPSG:3035 / ETRS89-LAEA Europe, following EPSG Guidance Note 7-2.
A = 6378137.0
INV_F = 298.257222101
F = 1.0 / INV_F
E2 = 2 * F - F * F
E = math.sqrt(E2)
LON0 = math.radians(10.0)
LAT0 = math.radians(52.0)
FE = 4321000.0
FN = 3210000.0


def q_of_phi(phi):
    s = math.sin(phi)
    return (1 - E2) * (s / (1 - E2 * s * s) - math.log((1 - E * s) / (1 + E * s)) / (2 * E))


QP = q_of_phi(math.pi / 2)
BETA0 = math.asin(q_of_phi(LAT0) / QP)
RQ = A * math.sqrt(QP / 2)
M0 = math.cos(LAT0) / math.sqrt(1 - E2 * math.sin(LAT0) ** 2)
D = A * M0 / (RQ * math.cos(BETA0))


def inverse_laea(x, y):
    x1 = x - FE
    y1 = y - FN
    rho = math.hypot(x1 / D, D * y1)
    if rho < 1e-9:
        return math.degrees(LON0), math.degrees(LAT0)
    ce = 2 * math.asin(min(1.0, rho / (2 * RQ)))
    beta = math.asin(
        math.cos(ce) * math.sin(BETA0)
        + (D * y1 * math.sin(ce) * math.cos(BETA0) / rho)
    )
    lon = LON0 + math.atan2(
        x1 * math.sin(ce),
        D * rho * math.cos(BETA0) * math.cos(ce) - D * D * y1 * math.sin(BETA0) * math.sin(ce),
    )
    target_q = QP * math.sin(beta)
    phi = beta
    for _ in range(12):
        q = q_of_phi(phi)
        s = math.sin(phi)
        dq = 2 * (1 - E2) * math.cos(phi) / (1 - E2 * s * s) ** 2
        step = (q - target_q) / dq
        phi -= step
        if abs(step) < 1e-12:
            break
    return round(math.degrees(lon), 5), round(math.degrees(phi), 5)


def signed_area(ring):
    return sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(ring, ring[1:])) / 2


def point_in_ring(point, ring):
    x, y = point
    inside = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
        if (y1 > y) != (y2 > y):
            crossing = (x2 - x1) * (y - y1) / (y2 - y1) + x1
            if x < crossing:
                inside = not inside
    return inside


def rings_to_multipolygon(rings):
    outers = [r for r in rings if signed_area(r) < 0]
    holes = [r for r in rings if signed_area(r) >= 0]
    if not outers and rings:
        outers = [max(rings, key=lambda r: abs(signed_area(r)))]
        holes = [r for r in rings if r is not outers[0]]
    polygons = [[outer] for outer in outers]
    for hole in holes:
        point = hole[0]
        containing = [i for i, outer in enumerate(outers) if point_in_ring(point, outer)]
        if containing:
            best = min(containing, key=lambda i: abs(signed_area(outers[i])))
            polygons[best].append(hole)
        else:
            polygons.append([hole])
    return polygons


def convert(source, output, variable, tolerance=1000):
    attributes = read_dbf(source.with_suffix('.dbf'))
    shapes = read_polygon_shapes(source)
    features = []
    for index, parts in enumerate(shapes):
        simplified = [simplify_ring(part, tolerance) for part in parts if len(part) >= 4]
        projected = [[[inverse_laea(x,y) for x,y in ring] for ring in polygon] for polygon in rings_to_multipolygon(simplified)]
        props = {k:v for k,v in attributes[index].items() if v not in (None,'')}
        features.append(dict(type='Feature',properties=props,geometry=dict(type='MultiPolygon',coordinates=projected)))
    geojson=dict(type='FeatureCollection',features=features)
    output.write_text('var '+variable+' = '+json.dumps(geojson,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
    return geojson

if __name__ == '__main__':
    result=convert(SOURCE, OUTPUT, 'json_Europe_1900', TOLERANCE_METRES)
    print(f'Wrote {OUTPUT}: {len(result["features"])} features')
