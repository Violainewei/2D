# 2D Path Problem

Find paths between two points in a 2D black-and-white image, traversing only black pixels.

## Requirements

```bash
pip install imageio numpy
```

## Usage

### Command Line

**Single path** — find a path from (start_x, start_y) to (end_x, end_y):

```bash
python path_2d.py <image> <start_x> <start_y> <end_x> <end_y>
```

**Two non-intersecting paths** — find paths for two pairs of points that don't share pixels:

```bash
python path_2d.py <image> <s1x> <s1y> <e1x> <e1y> <s2x> <s2y> <e2x> <e2y>
```

Coordinates are (row, col) matching numpy array indexing — (0, 0) is the top-left pixel.

### Python API

```python
import imageio.v3 as imageio
from path_2d import path_exists, find_path, visualize_path
from path_2d import find_two_non_intersecting_paths, visualize_two_paths

universe = imageio.imread('polygons.png')

# Check if path exists
print(path_exists(universe, 0, 0, 99, 99))  # True

# Find and visualize a path
path = find_path(universe, 0, 0, 99, 99)
visualize_path(universe, path, "output.png")

# Find two non-intersecting paths
result = find_two_non_intersecting_paths(
    universe, 0, 0, 99, 99,   # pair 1: top-left to bottom-right
    81, 0, 41, 71             # pair 2: bottom-left to mid-right
)
if result:
    visualize_two_paths(universe, result[0], result[1], "two_paths.png")
```

## Example Run

### Input image: `polygons.png`

A 100x100 grayscale image with white polygons on a black background. Black pixels (value 0) are traversable; white pixels (value 255) are walls.

### Single path

```bash
python path_2d.py polygons.png 0 0 99 99
```

Output:
```
Universe shape: (100, 100)
Finding path from (0,0) to (99,99)...
Path found! Length: 199 pixels
Path visualization saved to path_output.png
```

The algorithm finds the shortest path (BFS) from the top-left corner to the bottom-right corner, navigating around the white polygons. The path is drawn in red in `path_output.png`.

### Two non-intersecting paths

```bash
python path_2d.py polygons.png 0 0 99 99 81 0 41 71
```

Output:
```
Universe shape: (100, 100)
Finding two non-intersecting paths...
  Path 1: (0,0) → (99,99)
  Path 2: (81,0) → (41,71)
Both paths found! Path 1: 199 px, Path 2: 116 px
Two-path visualization saved to two_paths_output.png
```

Path 1 (red) goes from top-left to bottom-right. Path 2 (blue) goes from bottom-left to mid-right. The two paths do not share any pixels. Output is saved to `two_paths_output.png`.

## Algorithm

- **Path finding**: BFS (breadth-first search) guarantees the shortest path. 4-connected adjacency (up, down, left, right).
- **Non-intersecting paths**: Finds path 1 first, then finds path 2 with path 1's pixels blocked. If that fails, tries the reverse order (path 2 first, then path 1 avoiding it).
# 2D
