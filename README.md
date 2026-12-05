# Shortest Cycle Finder

A PyQt6 desktop app that finds and visualizes the shortest cycle in an undirected graph using BFS.

## Algorithm
Runs BFS from every vertex; a back edge (visited neighbor ≠ parent) reveals a cycle. Reconstructs the cycle via the lowest common ancestor and keeps the shortest.

Complexity: O(V × (V + E))

## Features
- Add edges interactively (`A-B` format)
- Load a built-in 12-node example graph
- Auto circular layout with cycle highlighted in red
- Input validation (no self-loops, no duplicates)
- Clear graph and start over

## Requirements
- Python 3.8+
- PyQt6

```bash
pip install PyQt6
```
## Usage
python SCF.py



