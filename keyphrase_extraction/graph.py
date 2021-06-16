from collections import defaultdict
from functools import partial
from scipy.sparse import csr_matrix
from abc import ABC, abstractmethod


class IGraph(ABC):

    @abstractmethod
    def increment_edge(self, a: str, b: str):
        raise NotImplementedError()

    @abstractmethod
    def as_csr_matrix(self) -> csr_matrix:
        raise NotImplementedError()

    @abstractmethod
    def get_node_index(self, node: str):
        raise NotImplementedError()

    @abstractmethod
    def freeze(self):
        raise NotImplementedError()


class BiDirectionalGraph(IGraph):
    def __init__(self):
        self.nodes = set()
        self.__node_index = None
        self.edges = defaultdict(partial(defaultdict, int))
        self.frozen = False

    def increment_edge(self, a: str, b: str):
        if self.frozen:
            raise RuntimeError('Cannot alter a frozen graph!')

        # add nodes
        self.nodes.add(a)
        self.nodes.add(b)

        # increment edge; as the graph is bi-directional, the edge a->b and b->a
        # have the same value, so we only need to store a->b for a <= b
        a, b = sorted([a, b])
        self.edges[a][b] += 1

    def get_node_index(self, node: str) -> int:
        # index needs update
        if not self.__node_index or len(self.__node_index) != len(self.nodes):
            self.__node_index = {k: i for i, k in enumerate(self.nodes)}

        return self.__node_index[node]

    def as_csr_matrix(self) -> csr_matrix:

        # construct csr matrix
        # it needs 3 arrays - row, col and data
        # for each k, the entry at row row[k], column col[k] has value data[k]
        # if multiple row[k], col[k] are provided, their data entries are summed
        # see docs -
        # https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html#scipy.sparse.csr_matrix
        row, col, data = [], [], []
        for a in self.edges:
            for b in self.edges[a]:
                ib = self.get_node_index(b)
                ia = self.get_node_index(a)

                # since the graph is bidirectional, we add both edges a->b and b->a for final matrix
                # see increment_edge()
                row.extend([ia, ib])
                col.extend([ib, ia])
                data.extend([self.edges[a][b]] * 2)

        N = len(self.__node_index)
        return csr_matrix((data, (row, col)), shape=(N, N))

    def freeze(self):
        self.frozen = True
