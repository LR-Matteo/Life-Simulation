from monde.cellule import Cellule

class Map:

    def __init__(self, map: dict[tuple[int, int], Cellule]):
        self.map = map
        

    def __repr__(self):
        lignes = []
        for (x, y), cellule in self.map.items():
            lignes.append(f"({x}, {y}) -> {repr(cellule)}")
        return "\n".join(lignes)