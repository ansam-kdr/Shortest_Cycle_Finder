from collections import deque
import sys
import math

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QGraphicsView,
    QGraphicsScene, QMessageBox
)

from PyQt6.QtGui import QPen, QBrush, QFont, QColor, QPainter
from PyQt6.QtCore import Qt


# --------------------------------------------------
# Algorithm: Find the shortest cycle using BFS
# --------------------------------------------------

def shortest_cycle(graph):
    shortest = float('inf')  # best cycle length seen so far
    best_path = []           # nodes forming that cycle

    for start in graph:      # try every node as a BFS source

        # initialise BFS state for this run
        distance = {start: 0}
        parent   = {start: None}
        queue    = deque([start])

        while queue:
            current_node = queue.popleft()

            for neighbor in graph[current_node]:

                if neighbor not in distance:
                    # first time we see this neighbor — record it and keep spreading
                    distance[neighbor] = distance[current_node] + 1
                    parent[neighbor]   = current_node
                    queue.append(neighbor)

                elif parent[current_node] != neighbor:
                    # already visited and not our direct parent → back edge = cycle found

                    # trace back from current_node to the BFS root
                    path_from_current = []
                    cursor = current_node
                    while cursor is not None:
                        path_from_current.append(cursor)
                        cursor = parent[cursor]

                    # trace back from neighbor to the BFS root
                    path_from_neighbor = []
                    cursor = neighbor
                    while cursor is not None:
                        path_from_neighbor.append(cursor)
                        cursor = parent[cursor]

                    # find where the two paths first meet (lowest common ancestor)
                    current_ancestors = set(path_from_current)
                    common_ancestor   = next(
                        node for node in path_from_neighbor
                        if node in current_ancestors
                    )

                    # keep only the segments up to the meeting point
                    current_to_ancestor  = path_from_current[
                        :path_from_current.index(common_ancestor) + 1
                    ]
                    neighbor_to_ancestor = path_from_neighbor[
                        :path_from_neighbor.index(common_ancestor)
                    ]

                    # join both halves and close the loop
                    cycle_path   = (
                        current_to_ancestor +
                        neighbor_to_ancestor[::-1] +  # reverse so direction is consistent
                        [current_node]                 # closing node = opening node
                    )
                    cycle_length = len(cycle_path) - 1  # edges = nodes - 1

                    # update global best if this cycle is shorter
                    if cycle_length < shortest:
                        shortest  = cycle_length
                        best_path = cycle_path

    if shortest == float('inf'):
        return -1, []  # no cycle exists in the graph

    return shortest, best_path

#since we run a full BFS from every node, and each BFS costs O(V + E) 
#where V is the number of vertices and E the number of edges, the total time complexity is:" O(V × (V + E))-> O(V^2 + V × E) which is polynomial in the size of the graph


# --------------------------------------------------
# Main application
# --------------------------------------------------

class ShortestCycleApp(QMainWindow):

    VERTEX_COLOR = QColor("#4472C4")
    EDGE_COLOR   = QColor("black")
    CYCLE_COLOR  = QColor("red")

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Shortest Cycle Finder")
        self.setMinimumSize(900, 650)
        self.graph           = {}
        self.fixed_positions = {}
        self.shortest_path   = []
        self.init_ui()

    # --------------------------------------------------
    # Build the UI
    # --------------------------------------------------

    def init_ui(self):

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(16, 16, 16, 16)
        central_widget.setLayout(main_layout)

        # Title
        title = QLabel("Shortest Cycle Finder")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont("Arial", 22, QFont.Weight.Bold))

        subtitle = QLabel(
            "Find the shortest cycle in an undirected graph using BFS"
        )
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # Edge input row
        input_layout = QHBoxLayout()

        self.edge_input = QLineEdit()
        self.edge_input.setPlaceholderText("Enter an edge (example: A-B)")
        self.edge_input.setEnabled(True)
        self.edge_input.setReadOnly(False)
        self.edge_input.setAttribute(
            Qt.WidgetAttribute.WA_InputMethodEnabled, True
        )
        self.edge_input.returnPressed.connect(self.add_edge)

        add_button = QPushButton("Add Edge")
        add_button.clicked.connect(self.add_edge)

        input_layout.addWidget(self.edge_input)
        input_layout.addWidget(add_button)
        main_layout.addLayout(input_layout)

        # Action buttons
        button_layout = QHBoxLayout()

        example_button = QPushButton("Load Example")
        example_button.clicked.connect(self.load_example)

        find_button = QPushButton("Find Shortest Cycle")
        find_button.clicked.connect(self.find_cycle)

        clear_button = QPushButton("Clear Graph")
        clear_button.clicked.connect(self.clear_graph)

        button_layout.addWidget(example_button)
        button_layout.addWidget(find_button)
        button_layout.addWidget(clear_button)
        main_layout.addLayout(button_layout)

        # Graph view
        self.scene = QGraphicsScene()

        self.graph_view = QGraphicsView(self.scene)
        self.graph_view.setMinimumHeight(400)
        self.graph_view.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.graph_view.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.graph_view.setInteractive(False)

        main_layout.addWidget(self.graph_view)

        # Result label
        self.result_label = QLabel("Result will appear here.")
        self.result_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.result_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        main_layout.addWidget(self.result_label)

        self.apply_stylesheet()

    # --------------------------------------------------
    # Stylesheet
    # --------------------------------------------------

    def apply_stylesheet(self):
        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #f4f6f9;
            }

            QLabel {
                color: #263238;
            }

            QLineEdit {
                padding: 8px;
                border: 1px solid #bdc3c7;
                border-radius: 5px;
                background-color: white;
                color: black;
                selection-background-color: #2471a3;
                selection-color: white;
            }

            QLineEdit:focus {
                border: 1px solid #2471a3;
            }

            QPushButton {
                background-color: #2471a3;
                color: white;
                padding: 9px;
                border: none;
                border-radius: 5px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #1a5276;
            }

            QGraphicsView {
                background-color: white;
                border: 1px solid #d5d8dc;
                border-radius: 5px;
            }
        """)

    # --------------------------------------------------
    # Add an edge
    # --------------------------------------------------

    def add_edge(self):

        edge = self.edge_input.text().strip()

        if "-" not in edge:
            QMessageBox.warning(
                self, "Invalid Input",
                "Enter an edge in the format A-B."
            )
            return

        edge_endpoints = edge.split("-")

        if len(edge_endpoints) != 2:
            QMessageBox.warning(
                self, "Invalid Input",
                "Enter exactly two vertices, for example A-B."
            )
            return

        source = edge_endpoints[0].strip()
        target = edge_endpoints[1].strip()

        if not source or not target:
            QMessageBox.warning(
                self, "Invalid Input",
                "Vertex names cannot be empty."
            )
            return

        if source == target:
            QMessageBox.warning(
                self, "Invalid Input",
                "Self-loops are not allowed."
            )
            return

        self.graph.setdefault(source, [])
        self.graph.setdefault(target, [])

        if target not in self.graph[source]:
            self.graph[source].append(target)
            self.graph[target].append(source)

        self.edge_input.clear()
        self.edge_input.setFocus()

        self.shortest_path = []
        self.result_label.setText("Graph updated.")
        self.draw_graph()

    # --------------------------------------------------
    # Load example graph
    # --------------------------------------------------
    def load_example(self):

        self.graph = {
            '1':  ['2', '6', '7', '3'],
            '2':  ['1', '3', '8'],
            '3':  ['2', '4', '9', '1'],
            '4':  ['3', '5', '10'],
            '5':  ['4', '6', '11'],
            '6':  ['5', '1', '12'],
            '7':  ['1', '8', '12'],        # removed '9'
            '8':  ['2', '7', '9'],
            '9':  ['3', '8', '10'],        # removed '7'
            '10': ['4', '9', '11'],
            '11': ['5', '10', '12'],
            '12': ['6', '7', '11'],
        }

        import math

        # Outer hexagon: nodes 1–6, evenly spaced, starting from top
        # Inner hexagon: nodes 7–12, rotated 30° and smaller radius
        # Extra inner nodes: 8, 9, 10 sit between the two rings

        cx, cy = 350, 300

        # Nodes 1-6 on the outer hexagon
        outer_radius = 250
        outer_nodes  = ['1', '2', '3', '4', '5', '6']

        # Nodes 7-12 on the inner hexagon
        inner_radius = 130
        inner_nodes  = ['7', '8', '9', '10', '11', '12']

        self.fixed_positions = {}

        for idx, node in enumerate(outer_nodes):
            angle = 2 * math.pi * idx / 6 - math.pi / 2
            self.fixed_positions[node] = (
                cx + outer_radius * math.cos(angle),
                cy + outer_radius * math.sin(angle),
            )

        for idx, node in enumerate(inner_nodes):
            # Rotate inner ring by 30° so nodes sit between outer ones
            angle = 2 * math.pi * idx / 6 - math.pi / 2 + math.pi / 6
            self.fixed_positions[node] = (
                cx + inner_radius * math.cos(angle),
                cy + inner_radius * math.sin(angle),
            )

        self.shortest_path = []
        self.result_label.setText("Example graph loaded.")
        self.draw_graph()
    # --------------------------------------------------
    # Compute layout positions
    # --------------------------------------------------

    def compute_positions(self, vertices):

        # Use fixed positions if available (e.g. loaded example)
        if all(v in self.fixed_positions for v in vertices):
            return {v: self.fixed_positions[v] for v in vertices}

        # Arrange nodes in a clean circle, sorted alphabetically
        # so the order is always consistent regardless of insertion order
        sorted_vertices = sorted(vertices)
        vertex_count    = len(sorted_vertices)
        radius          = 200
        positions       = {}

        for vertex_index, vertex in enumerate(sorted_vertices):
            # Start from the top (-90 degrees) so it looks natural
            angle = 2 * math.pi * vertex_index / vertex_count - math.pi / 2
            positions[vertex] = (
                radius * math.cos(angle),
                radius * math.sin(angle),
            )

        return positions

    # --------------------------------------------------
    # Draw the graph
    # --------------------------------------------------

    def draw_graph(self):

        self.scene.clear()

        if not self.graph:
            return

        vertices  = list(self.graph.keys())
        positions = self.compute_positions(vertices)

        node_radius = 28

        # Build cycle edge/vertex sets for highlighting
        cycle_edges = set()
        for step_index in range(len(self.shortest_path) - 1):
            cycle_start = self.shortest_path[step_index]
            cycle_end   = self.shortest_path[step_index + 1]
            cycle_edges.add(frozenset((cycle_start, cycle_end)))

        cycle_vertices = set(self.shortest_path)

        # Draw edges
        for current_node in self.graph:
            for neighbor in self.graph[current_node]:

                if vertices.index(current_node) < vertices.index(neighbor):

                    start_x, start_y = positions[current_node]
                    end_x,   end_y   = positions[neighbor]

                    edge = frozenset((current_node, neighbor))
                    pen  = QPen(
                        self.CYCLE_COLOR if edge in cycle_edges
                        else self.EDGE_COLOR,
                        5 if edge in cycle_edges else 3
                    )
                    pen.setCapStyle(Qt.PenCapStyle.RoundCap)

                    self.scene.addLine(start_x, start_y, end_x, end_y, pen)

        # Draw vertices
        for vertex in vertices:

            x, y = positions[vertex]

            in_cycle   = vertex in cycle_vertices
            brush      = QBrush(self.CYCLE_COLOR if in_cycle else self.VERTEX_COLOR)
            text_color = Qt.GlobalColor.white if in_cycle else Qt.GlobalColor.black

            self.scene.addEllipse(
                x - node_radius, y - node_radius,
                node_radius * 2, node_radius * 2,
                QPen(Qt.PenStyle.NoPen),
                brush
            )

            vertex_label = self.scene.addText(
                vertex, QFont("Arial", 18, QFont.Weight.Bold)
            )
            vertex_label.setDefaultTextColor(text_color)
            vertex_label.setPos(
                x - vertex_label.boundingRect().width()  / 2,
                y - vertex_label.boundingRect().height() / 2,
            )

        bounding_rect = self.scene.itemsBoundingRect().adjusted(-30, -30, 30, 30)
        self.scene.setSceneRect(bounding_rect)
        self.graph_view.fitInView(bounding_rect, Qt.AspectRatioMode.KeepAspectRatio)

    # --------------------------------------------------
    # Resize handler
    # --------------------------------------------------

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.graph:
            self.graph_view.fitInView(
                self.scene.sceneRect(),
                Qt.AspectRatioMode.KeepAspectRatio
            )

    # --------------------------------------------------
    # Find shortest cycle
    # --------------------------------------------------

    def find_cycle(self):

        if not self.graph:
            QMessageBox.warning(
                self, "Empty Graph",
                "Please add vertices and edges first."
            )
            return

        length, path = shortest_cycle(self.graph)

        if length == -1:
            self.shortest_path = []
            self.result_label.setText("No cycle found in the graph.")
        else:
            self.shortest_path = path
            path_text = " → ".join(path)
            self.result_label.setText(
                f"Shortest cycle length: {length}\n"
                f"Cycle path: {path_text}"
            )

        self.draw_graph()

    # --------------------------------------------------
    # Clear graph
    # --------------------------------------------------

    def clear_graph(self):
        self.graph           = {}
        self.fixed_positions = {}
        self.shortest_path   = []
        self.scene.clear()
        self.result_label.setText("Graph cleared.")


# --------------------------------------------------
# Entry point
# --------------------------------------------------

if __name__ == "__main__":
    app    = QApplication(sys.argv)
    window = ShortestCycleApp()
    window.show()
    sys.exit(app.exec())