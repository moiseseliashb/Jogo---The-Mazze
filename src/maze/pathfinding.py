from collections import deque

class PathFinding:

    def __init__(self, maze):
        self.maze = maze

    
    def find_path(self, start, target):
        distances, previous = self._search(start)

        if target not in distances:
            return None

        
        return self._reconstruct_path(
            previous,
            target
        )

    def has_path(self, start, target):

        distances, _ = self._search(start)

        return target in distances
    
    def get_reachable_cells(self, start):
        distances, _ = self._search(start)

        return distances
    
    def get_farthest_cell(self, start):
        distances, _ = self._search(start)

        if not distances:
            return None

        
        return max(
            distances,
            key=distances.get
        )
    
    def _search(self, start):
        if not self.maze.is_valid_cell(*start):
            return {}, {}
        
        if not self.maze.is_open(*start):
            return {}, {}
        
        queue = deque([start])

        distances = {
            start: 0
        }

        previous = {
            start: None
        }

        while queue:

            current = queue.popleft()

            row, column = current

            neighbors = [
                (row - 1, column),
                (row + 1, column),
                (row, column - 1),
                (row, column + 1)
            ]

            for neighbor in neighbors:

                if neighbor in previous:
                    continue

                neighbor_row, neighbor_column = neighbor

                if not self.maze.is_valid_cell(
                    neighbor_row,
                    neighbor_column):
                    continue

                if not self.maze.is_open(
                    neighbor_row,
                    neighbor_column):
                    continue

                distances[neighbor] = (     distances[current] + 1
                )

                previous[neighbor] = current

                queue.append(neighbor)
        
        return distances, previous
    

    def _reconstruct_path(self, previous, target):

        path = []

        current = target

        while current is not None:
            path.append(current)
            current = previous[current]
        
        path.reverse()

        return path

    
    def world_to_cell(self, position):
        column = int(position.x // self.maze.cell_size)
        row = int(position.y // self.maze.cell_size)

        return row, column