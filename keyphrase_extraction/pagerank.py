import numpy as np
import scipy.sparse as sparse

from graph import IGraph
from typing import Union, List
from utils import optional_pbar
from itertools import chain, combinations


class PageRank:
    def __init__(self, *, graph: IGraph = None, sequence_length=3, damping=1e-5, verbose=False):
        self.graph = graph
        self.damping = damping
        self.sequence_length = sequence_length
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

    @classmethod
    def __get_proper_subsets(cls, elements):
        for subset in chain.from_iterable(combinations(elements, k) for k in range(2, len(elements))):
            yield list(subset)

    def compute(self):
        # prepare a stochastic CSR transition matrix
        if self.verbose:
            print('Exporting CSR matrix from graph...')
        self.__transition_matrix = self.graph.as_csr_matrix()

        if self.verbose:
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
            if len(item) == 1:
                return self._get_node_rank(item[0])
            return self._get_node_sequence_rank(item)

        return self._get_node_rank(item)

    def _get_node_sequence_rank(self, sequence):
        """Computes the sequence rank as the probability of any transition sequence containing all the nodes
         in sequence in the markov chain."""
        N = len(sequence)
        indices = [self.graph.get_node_index(node) for node in sequence]
        inter_node_transition = self.__transition_matrix[indices][:, indices].todense()
        limiting_node_distribution = self.__page_rank[indices]

        # probability of any sequence containing some of the nodes in `sequence`
        sequence_prob = np.sum(
            limiting_node_distribution * np.linalg.matrix_power(inter_node_transition, self.sequence_length)
        )

        # subtract probability of any subsequence, or a sequence containing only some of the nodes in `sequence`
        for subset in self.__get_proper_subsets(np.arange(N)):
            subset_limit_dist = limiting_node_distribution[subset]
            subset_inter_node_trans = inter_node_transition[subset][:, subset]
            sequence_prob -= np.sum(
                subset_limit_dist.dot(np.linalg.matrix_power(subset_inter_node_trans, self.sequence_length))
            )

        return sequence_prob

    def _get_node_rank(self, item):
        try:
            return self.sequence_length * (
                    self.__page_rank[self.graph.get_node_index(item)] ** self.sequence_length
            )
        except KeyError:
            # unseen node
            return 0.
