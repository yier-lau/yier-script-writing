#!/usr/bin/env python3
"""Plot script-grounded, interval-average information density as an SVG."""

import argparse
from decimal import Decimal, ROUND_CEILING
from html import escape
import json
from pathlib import Path
import sys


TIMING = {"actual": "按提供的实际时间戳", "estimated": "预计口播时间", "mixed": "实测时间戳与估时混合"}
COLORS = {"value": "#1d5d61", "issue": "#a3313f"}


def number(value):
    if type(value) not in (Decimal, int):
        raise ValueError("时间必须为 JSON 数字")
    seconds = Decimal(value)
    if not seconds.is_finite() or seconds < 0:
        raise ValueError("时间必须为有限的非负数")
    return seconds


def load_analysis(path):
    data = json.loads(path.read_text(encoding="utf-8-sig"), parse_float=Decimal)
    if not isinstance(data, dict) or data.get("timing") not in TIMING:
        raise ValueError("timing 必须为 actual、estimated 或 mixed")
    rows = data.get("intervals")
    if not isinstance(rows, list) or not rows:
        raise ValueError("intervals 必须包含至少一个区间")
    intervals = []
    start = Decimal(0)
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"end", "units"}:
            raise ValueError("每个区间应只包含 end 和 units，起点取上一区间终点")
        end = number(row["end"])
        units = row["units"]
        if end <= start:
            raise ValueError("区间终点必须递增，且首个终点大于 0")
        if not isinstance(units, list) or any(not isinstance(u, str) or not u.strip() for u in units):
            raise ValueError("units 应为非空语义描述字符串组成的列表，无新增时使用 []")
        density = Decimal(10 * len(units)) / (end - start)
        intervals.append((start, end, len(units), density))
        start = end

    markers = data.get("markers", [])
    if not isinstance(markers, list):
        raise ValueError("markers 必须为列表")
    points = []
    for marker in markers:
        if not isinstance(marker, dict) or set(marker) != {"time", "label", "kind"}:
            raise ValueError("标注需包含 time、label 和 kind")
        time = number(marker["time"])
        label, kind = marker["label"], marker["kind"]
        if time > start or not isinstance(label, str) or not label.strip() or kind not in COLORS:
            raise ValueError("标注须处于稿件时间内，包含非空标签及 value 或 issue 类型")
        points.append((time, label.strip(), kind))
    return data["timing"], intervals, sorted(points, key=lambda point: point[0])


def tick_step(target):
    scale = Decimal(10) ** target.adjusted()
    return next(scale * size for size in (1, 2, 5, 10) if scale * size >= target)


def ticks(limit, step):
    return [index * step for index in range(int(limit / step) + 1)]


def svg_text(x, y, value, attributes=""):
    return f'<text x="{x}" y="{y}" {attributes}>{escape(str(value))}</text>'


def draw_svg(timing, intervals, markers):
    width, left, right, top, bottom = 980, 84, 930, 143, 388
    total = intervals[-1][1]
    peak = max(row[3] for row in intervals) or Decimal(1)
    y_step = tick_step(peak / 5)
    y_limit = (peak / y_step).to_integral_value(rounding=ROUND_CEILING) * y_step

    def x(time):
        return f"{left + (right - left) * (time / total):.3f}"

    def y(density):
        return f"{bottom - (bottom - top) * (density / y_limit):.3f}"

    height = 520 + 31 * len(markers)
    description = "；".join(f"{start:g}–{end:g} 秒：{density:.2f}" for start, end, _, density in intervals)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="chart-title chart-desc">',
        '<title id="chart-title">口播文案信息密度</title>',
        f'<desc id="chart-desc">每 10 秒新增语义单元数。{description}。</desc>',
        f'<rect width="{width}" height="{height}" rx="20" fill="#f8f7f3"/>',
        '<g font-family="PingFang SC, Hiragino Sans GB, Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="#25272c">',
        svg_text(left, 62, "口播文案信息密度", 'font-size="34" font-weight="700"'),
        svg_text(left, 97, f"{TIMING[timing]} · 共 {total:g} 秒 · 每 10 秒新增语义单元数", 'font-size="17" fill="#525762"'),
    ]
    for value in ticks(y_limit, y_step):
        pos = y(value)
        parts.append(f'<path d="M {left} {pos} H {right}" stroke="#dededb"/>')
        parts.append(svg_text(left - 14, Decimal(pos) + 5, f"{value:g}", 'text-anchor="end" font-size="15"'))
    previous_x = Decimal(left - 100)
    for time in [Decimal(0), *(end for _, end, _, _ in intervals)]:
        pos = Decimal(x(time))
        if time != total and (pos - previous_x < 55 or right - pos < 55):
            continue
        parts.append(f'<path d="M {pos} {bottom} v 6" stroke="#6a6c72"/>')
        parts.append(svg_text(pos, bottom + 25, f"{time:g}", 'text-anchor="middle" font-size="15"'))
        previous_x = pos

    path = f"M {x(Decimal(0))} {y(intervals[0][3])}"
    for _, end, _, density in intervals:
        path += f" V {y(density)} H {x(end)}"
    parts.append(f'<path d="{path}" fill="none" stroke="#25272c" stroke-width="3.6" stroke-linejoin="round"/>')

    for index, (time, label, kind) in enumerate(markers, 1):
        pos, color = x(time), COLORS[kind]
        parts.append(f'<path d="M {pos} {top} V {bottom}" stroke="{color}" stroke-width="1.2" stroke-dasharray="4 5"/>')
        row = 454 + (index - 1) * 31
        parts.append(svg_text(pos, top - 8 - ((index - 1) % 3) * 13, index, f'text-anchor="middle" font-size="13" font-weight="700" fill="{color}"'))
        heading = "价值" if kind == "value" else "检查"
        parts.append(svg_text(left, row, f"{index}   {time:g} 秒 · {heading} · {label}", f'font-size="17" fill="{color}"'))

    for start, end, _, density in intervals:
        if Decimal(x(end)) - Decimal(x(start)) < 52:
            continue
        level = Decimal(y(density))
        label_y = level + 23 if level < top + 22 else level - 11
        center = Decimal(x((start + end) / 2))
        parts.append(f'<rect x="{center - 23}" y="{label_y - 15}" width="46" height="20" rx="4" fill="#f8f7f3"/>')
        parts.append(svg_text(center, label_y, f"{density:.2f}", 'text-anchor="middle" font-size="14" font-weight="600"'))

    parts.append(svg_text(right, bottom + 48, "口播时间（秒）", 'text-anchor="end" font-size="15"'))
    parts.append(svg_text(left, height - 25, "区间平均密度 · 发布前理论分析", 'font-size="14" fill="#525762"'))
    parts.extend(("</g>", "</svg>"))
    return "\n".join(parts) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("analysis", type=Path, help="当前稿件的分析 JSON")
    parser.add_argument("svg", type=Path, help="输出 SVG 文件")
    args = parser.parse_args()
    try:
        if args.svg.suffix.lower() != ".svg":
            raise ValueError("输出路径须以 .svg 结尾")
        if args.analysis.resolve() == args.svg.resolve():
            raise ValueError("输入与输出路径须不同")
        timing, intervals, markers = load_analysis(args.analysis)
        args.svg.write_text(draw_svg(timing, intervals, markers), encoding="utf-8")
    except (OSError, ValueError, TypeError, ArithmeticError) as error:
        parser.exit(2, f"绘图失败：{error}\n")

    print("start_s\tend_s\tunits\tdensity_per_10s")
    for start, end, count, density in intervals:
        print(f"{start:f}\t{end:f}\t{count}\t{density:.2f}")


if __name__ == "__main__":
    main()
