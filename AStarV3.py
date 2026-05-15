import matplotlib.pyplot as plt
import numpy as np
import matplotlib.patches as patches
import networkx as nx
from queue import PriorityQueue

# Define the hexagon grid size
rows = 6
cols = 10

# Define hexagon properties
hex_height = 1
hex_width = np.sqrt(3) / 2 * hex_height

# Define the colors for different elements
color_map = {
    'trap1': 'violet',
    'trap2': 'plum',
    'trap3': 'orchid',
    'trap4': 'thistle',
    'reward1': 'mediumseagreen',
    'reward2': 'limegreen',
    'treasure': 'gold',
    'obstacle': 'dimgray',
    'empty': 'white',
    'entry': 'skyblue'
}

# Define the hex grid with traps, rewards, treasures, and obstacles
grid_elements = [
    ['empty',    'empty',   'empty',    'empty',     'empty',     'reward2',  'empty',    'empty',      'empty',    'empty'],
    ['empty',    'empty',   'trap2',    'treasure',  'obstacle',  'empty',    'obstacle', 'obstacle',   'empty',    'empty'],
    ['obstacle', 'reward1', 'empty',    'obstacle',  'empty',     'trap3',    'obstacle', 'treasure',   'empty',    'treasure'],
    ['empty',    'empty',   'obstacle', 'empty',     'obstacle',  'empty',    'empty',    'reward2',    'trap1',    'empty'],
    ['empty',    'trap1',   'empty',    'trap4',     'treasure',  'empty',    'trap3',    'empty',      'obstacle', 'empty'],
    ['entry',    'empty',   'empty',    'empty',     'reward1',   'empty',    'empty',    'empty',      'empty',    'empty'],
]

# Convert grid coordinates to graph nodes
def to_node(row, col):
    return row * cols + col

# Convert graph nodes to grid coordinates
def to_grid(node):
    return node // cols, node % cols

# Create the hexagonal grid and graph
fig, ax = plt.subplots(1)
ax.set_aspect('equal')
G = nx.Graph()

# Initialize graph nodes
for row in range(rows):
    for col in range(cols):
        # Calculate the position of the hexagon
        x = col * hex_width * 1.5
        y = row * hex_height * np.sqrt(5) / 2 + (col % 2) * hex_height * np.sqrt(3) / 4
        node = to_node(row, col)
        G.add_node(node, pos=(x, y), element=grid_elements[row][col])
        color = color_map[grid_elements[row][col]]
        hexagon = patches.RegularPolygon((x, y), numVertices=6, radius=hex_height / np.sqrt(3),
                                         orientation=np.radians(30), facecolor=color, edgecolor='black')
        ax.add_patch(hexagon)

# Add a legend
legend_handles = [patches.Patch(color=color, label=label) for label, color in color_map.items()]
plt.legend(handles=legend_handles, loc='upper right', bbox_to_anchor=(1.15, 1))

# Define movement penalties, to calculate the value(weight) of each element in the grid
penalties = {
    'trap1': 4,
    'trap2': 4,
    'trap3': 4,
    'trap4': 4,
    'reward1': 0.5,
    'reward2': 0.5,
    'treasure': 1,
    'obstacle': float('inf'), # Infinite penalty for obstacles (not passable)
    'empty': 1,    # Penalty for empty cells (not affect the value)
    'entry': 1     # (dont remove, need to have this, if remove the code will not work)
}

# Add graph edges with weights based on penalties
for row in range(rows):
    for col in range(cols):
        current = to_node(row, col)
        if grid_elements[row][col] == 'obstacle':
            continue
        neighbors = [
            (row - 1, col), (row + 1, col), (row, col - 1), (row, col + 1),
            (row - 1, col + 1) if col % 2 == 0 else (row + 1, col + 1),
            (row - 1, col - 1) if col % 2 == 0 else (row + 1, col - 1)
        ]
        for nr, nc in neighbors:
            if 0 <= nr < rows and 0 <= nc < cols and grid_elements[nr][nc] != 'obstacle':
                neighbor = to_node(nr, nc)
                weight = penalties[grid_elements[nr][nc]]
                G.add_edge(current, neighbor, weight=weight)

# A* search algorithm
def a_star_search(graph, start, goal):
    open_set = PriorityQueue()  # Priority queue to hold nodes to explore
    open_set.put((0, start))    # Initialize with start node
    came_from = {}  # Dictionary to hold the path
    g_score = {node: float('inf') for node in graph.nodes} # Cost from start to each node
    g_score[start] = 0
    f_score = {node: float('inf') for node in graph.nodes} # Estimated cost from start to goal through each node
    f_score[start] = heuristic(start, goal)

    while not open_set.empty():
        _, current = open_set.get()  # Get the node with the lowest f_score

        if current == goal:
            return reconstruct_path(came_from, current)  # Reconstruct the path if goal is reached

        for neighbor in graph.neighbors(current):
            tentative_g_score = g_score[current] + graph.edges[current, neighbor]['weight']
            if tentative_g_score < g_score[neighbor]:
                came_from[neighbor] = current  # Update path
                g_score[neighbor] = tentative_g_score  # Update cost
                f_score[neighbor] = g_score[neighbor] + heuristic(neighbor, goal)
                open_set.put((f_score[neighbor], neighbor))

    return []

# Heuristic function for A* (Euclidean distance, find the straight line distance from current location to goal)
def heuristic(node, goal):
    x1, y1 = G.nodes[node]['pos']
    x2, y2 = G.nodes[goal]['pos']
    return np.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)

# Reconstruct path from came_from map
def reconstruct_path(came_from, current):
    total_path = [current]
    while current in came_from:
        current = came_from[current]
        total_path.append(current)
    return total_path[::-1]

# Plot the path on the graph
def plot_path(graph, path):
    pos = nx.get_node_attributes(graph, 'pos')
    nx.draw(graph, pos, with_labels=False, node_size=0, node_color='white', edge_color='none')
    nx.draw_networkx_nodes(graph, pos, nodelist=path, node_color='orange', node_size=500)
    edges_in_path = [(path[n], path[n+1]) for n in range(len(path)-1)]
    nx.draw_networkx_edges(graph, pos, edgelist=edges_in_path, edge_color='orange', width=2)
    plt.show()

# Define start node
start = to_node(5, 0)

# Identify all treasure nodes
treasures = [to_node(1, 3), to_node(4, 4), to_node(2, 7), to_node(2, 9)]

# Function to find the path to collect all treasures
def collect_all_treasures(start, treasures):
    path = [start]
    current_position = start
    remaining_treasures = set(treasures)
    total_energy = 100  # Starting energy
    total_steps = 0
    energy_multiplier = 1
    step_multiplier = 1

    while remaining_treasures:
        closest_treasure = min(remaining_treasures, key=lambda treasure: heuristic(current_position, treasure)) #Finds the closest treasure to the current position using the heuristic function
        partial_path = a_star_search(G, current_position, closest_treasure) #Use the A* search algorithm to find a path from the current position to the closest treasure
        if not partial_path:
            break #If no path is found, breaks out of the loop.

        for node in partial_path[1:]: #Iterates over the nodes in the found path
            total_steps += step_multiplier
            total_energy -= energy_multiplier

            if total_energy <= 0:
                print("Ran out of energy!")
                return path, total_energy, total_steps

            path.append(node)
            element = G.nodes[node]['element']
            current_position = node
            if element == 'reward1':
                energy_multiplier /= 2
            elif element == 'reward2':
                step_multiplier /= 2
            elif element == 'trap1':
                energy_multiplier *= 2
            elif element == 'trap2':
                step_multiplier *= 2
            elif element == 'trap3':
                direction = path[-3] - path[-1] if len(path) > 1 else 0
                current_position += direction
                path.append(current_position)
            elif element == 'trap4':
                treasures = [t for t in treasures if t in path]
                remaining_treasures = set(treasures) - set(path)
                return path, total_energy, total_steps
            elif element == 'treasure':
                remaining_treasures.remove(node) #remove this node from the remaining treasure list

    return path, total_energy, total_steps

# Find the path to collect all treasures
treasure_path, remaining_energy, total_steps = collect_all_treasures(start, treasures)
print("Treasure Path:", [to_grid(node) for node in treasure_path])
print("Remaining Energy:", remaining_energy)
print("Total Steps:", total_steps)

# Plot the treasure path
plot_path(G, treasure_path)