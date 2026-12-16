def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def astar(grid, start, goal):
    open_list = [start]
    came_from = {}
    g_score = {start: 0}
    f_score = {start: heuristic(start, goal)}

    while open_list:
        current = min(open_list,key=lambda node: f_score.get(node, float("inf")))
        if current == goal:
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.reverse()
            return path
        open_list.remove(current)
        x, y = current
        neighbours = [
            (x + 1, y),
            (x - 1, y),
            (x, y + 1),
            (x, y - 1)]

        for neighbour in neighbours:

            nx, ny = neighbour

            # Check grid boundaries
            if ny < 0 or ny >= len(grid):
                continue

            if nx < 0 or nx >= len(grid[0]):
                continue

            # Check for walls
            if grid[ny][nx] == 1:
                continue

            tentative_g = g_score[current] + 1

            if tentative_g < g_score.get(neighbour, float("inf")):

                came_from[neighbour] = current

                g_score[neighbour] = tentative_g

                f_score[neighbour] = (tentative_g + heuristic(neighbour, goal))

                if neighbour not in open_list:
                    open_list.append(neighbour)

    return []
