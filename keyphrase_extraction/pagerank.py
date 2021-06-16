import numpy as np
import scipy.sparse as sparse

from graph import IGraph
from typing import Union, List
from utils import optional_pbar


class PageRank:
    def __init__(self, *, graph: IGraph = None, damping=1e-5, verbose=False):
        self.graph = graph
        self.damping = damping
        self.__transition_matrix = None
        self.__page_rank = None
        self.__computed = False
        self.verbose = verbose

    def __as_stochastic(self, transition_matrix: sparse.csr_matrix) -> sparse.csr_matrix:
        """Divides each row by its sum to retrieve a stochastic matrix from the given transition rate matrix"""
        if self.verbose:
            print('Computing row sums...')
        row_sums = transition_matrix.sum(axis=1).flatten()
        row_scalar = sparse.spdiags(1 / row_sums, 0, *transition_matrix.shape, format='csr')

        if self.verbose:
            print('Normalizing transition rate matrix with row sums...')
        return row_scalar * transition_matrix

    def __get_limiting_distribution(self, P: sparse.csr_matrix, prior=None, max_iter=1000, alpha=1e-3) -> np.ndarray:
        """
        Parameters
        ----------
        P
            The transition probability matrix.
        prior
            The prior node probability distribution. If not specified, a uniform distribution is used.
        max_iter
            The maximal amount of iterations.
        alpha
            The minimal amount of change to the limiting distribution to continue the iterative approach.
        Returns
        -------
            the limiting distribution of the markov chain specified by its transition probability matrix P
        """
        N = P.shape[0]
        assert P.shape[0] == P.shape[1] and len(P.shape) == 2, 'Expected a square matrix!'
        assert prior is None or len(prior) == N, 'Expected prior of size N=P.shape[0]!'

        if prior is None:
            prior = 1/N * np.ones(N)

        pi = prior

        if self.verbose:
            print('Computing limiting distribution...')

        pbar = optional_pbar(self.verbose)
        for _ in pbar(range(max_iter), total=max_iter):
            new_pi = (1 - self.damping) * (pi * P) + self.damping * prior
            change = np.absolute(pi - new_pi).sum()
            pi = new_pi

            if change <= alpha:
                break

        return pi

    def compute(self):
        # prepare a stochastic CSR transition matrix
        if self.verbose:
            print('Exporting CSR matrix from graph...')
        self.__transition_matrix = self.graph.as_csr_matrix()

        if self.verbose:
            print(f'Using {self.__transition_matrix.shape[0]} tokens with sufficient frequency.')
            print('Converting transition rate matrix to a transition probability matrix...')
        self.__transition_matrix = self.__as_stochastic(self.__transition_matrix)
        # compute limiting distribution with default uniform prior probability
        self.__page_rank = self.__get_limiting_distribution(self.__transition_matrix)

        self.__computed = True

    def __getitem__(self, item: Union[List[str], str]):
        if not self.__computed:
            raise RuntimeError('Cannot retrieve page ranks as they are not computed, '
                               'please execute the compute() method')

        if isinstance(item, list):
            return self._get_node_sequence_rank(item)

        return self._get_node_rank(item)

    def _get_node_sequence_rank(self, sequence):
        return np.sum([self._get_node_rank(node) for node in sequence])

    def _get_node_rank(self, item):
        try:
            return self.__page_rank[self.graph.get_node_index(item)]
        except KeyError:
            # unseen node
            return 0.
