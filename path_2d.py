"""
2D Path Problem
===============
Given a 2D universe (black/white image), find paths between points on black pixels.

Features:
1. Determine if a path exists between two points (only crossing black pixels)
2. Visualize a valid path on the image
3. Find two non-intersecting paths for two pairs of points
"""

import numpy as np
from collections import deque
from typing import Optional, List, Tuple

try:
    import imageio.v3 as imageio
except ImportError:
    import imageio


def _is_black(pixel) -> bool:
    """Check if a pixel is black (handles grayscale and RGB)."""
    if isinstance(pixel, np.ndarray):
        return np.all(pixel == 0)
    return pixel == 0


def _get_neighbors(x: int, y: int, h: int, w: int) -> List[Tuple[int, int]]:
    """Get 4-connected neighbors within bounds."""
    neighbors = []
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        nx, ny = x + dx, y + dy
        if 0 <= nx < h and 0 <= ny < w:
            neighbors.append((nx, ny))
    return neighbors


def path_exists(
    universe: np.ndarray,
    start_x: int, start_y: int,
    end_x: int, end_y: int
) -> bool:
    """
    Determine whether a path exists between (start_x, start_y) and (end_x, end_y)
    that only crosses black pixels.

    Args:
        universe: 2D image array (black pixels = 0, white pixels = 255)
        start_x, start_y: starting point coordinates
        end_x, end_y: ending point coordinates

    Returns:
        True if a path exists, False otherwise
    """
    return find_path(universe, start_x, start_y, end_x, end_y) is not None


def find_path(
    universe: np.ndarray,
    start_x: int, start_y: int,
    end_x: int, end_y: int,
    blocked: Optional[set] = None
) -> Optional[List[Tuple[int, int]]]:
    """
    Find a path between two points using BFS (shortest path).

    Args:
        universe: 2D image array
        start_x, start_y: starting point
        end_x, end_y: ending point
        blocked: optional set of (x, y) tuples that cannot be used

    Returns:
        List of (x, y) tuples representing the path, or None if no path exists
    """
    if blocked is None:
        blocked = set()

    h = universe.shape[0]
    w = universe.shape[1]

    start = (start_x, start_y)
    end = (end_x, end_y)

    if not _is_black(universe[start_x, start_y]):
        return None
    if not _is_black(universe[end_x, end_y]):
        return None
    if start in blocked or end in blocked:
        return None

    if start == end:
        return [start]

    visited = {start}
    queue = deque([(start, [start])])

    while queue:
        (cx, cy), path = queue.popleft()

        for nx, ny in _get_neighbors(cx, cy, h, w):
            if (nx, ny) in visited or (nx, ny) in blocked:
                continue
            if not _is_black(universe[nx, ny]):
                continue

            new_path = path + [(nx, ny)]

            if (nx, ny) == end:
                return new_path

            visited.add((nx, ny))
            queue.append(((nx, ny), new_path))

    return None


def visualize_path(
    universe: np.ndarray,
    path: List[Tuple[int, int]],
    output_file: str,
    color: Tuple[int, int, int] = (255, 0, 0)
) -> None:
    """
    Visualize a path on the image and save to file.

    Args:
        universe: 2D image array
        path: list of (x, y) tuples
        output_file: path to save the output image
        color: RGB color for the path (default: red)
    """
    if len(universe.shape) == 2:
        img = np.stack([universe] * 3, axis=-1)
    else:
        img = universe.copy()

    for x, y in path:
        img[x, y] = color

    imageio.imwrite(output_file, img.astype(np.uint8))
    print(f"Path visualization saved to {output_file}")


def find_two_non_intersecting_paths(
    universe: np.ndarray,
    start1_x: int, start1_y: int, end1_x: int, end1_y: int,
    start2_x: int, start2_y: int, end2_x: int, end2_y: int
) -> Optional[Tuple[List[Tuple[int, int]], List[Tuple[int, int]]]]:
    """
    Find two non-intersecting paths for two pairs of points.

    Strategy: find path 1 first, then find path 2 avoiding path 1's pixels.
    If that fails, try the reverse order.

    Args:
        universe: 2D image array
        start1_x, start1_y, end1_x, end1_y: first pair of points
        start2_x, start2_y, end2_x, end2_y: second pair of points

    Returns:
        Tuple of (path1, path2) or None if no non-intersecting paths exist
    """
    # Try: find path1 first, then path2 avoiding path1
    path1 = find_path(universe, start1_x, start1_y, end1_x, end1_y)
    if path1 is not None:
        blocked = set(path1)
        path2 = find_path(universe, start2_x, start2_y, end2_x, end2_y, blocked=blocked)
        if path2 is not None:
            return path1, path2

    # Try: find path2 first, then path1 avoiding path2
    path2 = find_path(universe, start2_x, start2_y, end2_x, end2_y)
    if path2 is not None:
        blocked = set(path2)
        path1 = find_path(universe, start1_x, start1_y, end1_x, end1_y, blocked=blocked)
        if path1 is not None:
            return path1, path2

    return None


def visualize_two_paths(
    universe: np.ndarray,
    path1: List[Tuple[int, int]],
    path2: List[Tuple[int, int]],
    output_file: str
) -> None:
    """Visualize two paths in different colors (red and blue)."""
    if len(universe.shape) == 2:
        img = np.stack([universe] * 3, axis=-1)
    else:
        img = universe.copy()

    for x, y in path1:
        img[x, y] = (255, 0, 0)  # red
    for x, y in path2:
        img[x, y] = (0, 0, 255)  # blue

    imageio.imwrite(output_file, img.astype(np.uint8))
    print(f"Two-path visualization saved to {output_file}")


# --- Demo / CLI ---

if __name__ == "__main__":
    import sys

    if len(sys.argv) < 6:
        print("Usage: python path_2d.py <image> <start_x> <start_y> <end_x> <end_y>")
        print("       python path_2d.py <image> <s1x> <s1y> <e1x> <e1y> <s2x> <s2y> <e2x> <e2y>")
        sys.exit(1)

    img_path = sys.argv[1]
    universe = imageio.imread(img_path)

    if len(sys.argv) == 6:
        sx, sy, ex, ey = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])

        print(f"Universe shape: {universe.shape}")
        print(f"Finding path from ({sx},{sy}) to ({ex},{ey})...")

        path = find_path(universe, sx, sy, ex, ey)
        if path:
            print(f"Path found! Length: {len(path)} pixels")
            visualize_path(universe, path, "path_output.png")
        else:
            print("No path exists.")

    elif len(sys.argv) == 10:
        s1x, s1y, e1x, e1y = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
        s2x, s2y, e2x, e2y = int(sys.argv[6]), int(sys.argv[7]), int(sys.argv[8]), int(sys.argv[9])

        print(f"Universe shape: {universe.shape}")
        print(f"Finding two non-intersecting paths...")
        print(f"  Path 1: ({s1x},{s1y}) → ({e1x},{e1y})")
        print(f"  Path 2: ({s2x},{s2y}) → ({e2x},{e2y})")

        result = find_two_non_intersecting_paths(
            universe, s1x, s1y, e1x, e1y, s2x, s2y, e2x, e2y
        )
        if result:
            path1, path2 = result
            print(f"Both paths found! Path 1: {len(path1)} px, Path 2: {len(path2)} px")
            visualize_two_paths(universe, path1, path2, "two_paths_output.png")
        else:
            print("No non-intersecting paths exist.")
