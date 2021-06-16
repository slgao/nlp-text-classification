from tqdm import tqdm


def identity(x, **kwargs):
    return x


def optional_pbar(active=False):
    return tqdm if active else identity


