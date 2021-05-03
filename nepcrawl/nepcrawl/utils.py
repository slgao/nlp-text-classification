import hashlib
from pathlib import Path
from nepcrawl.settings import PDF_DIR, VAR_DIR


def url_to_local_file(url: str) -> Path:
    """
    Retrieves a directory where the PDF from the given URL should be stored locally.
    The path is relative to the 'var' directory
    """
    file_name = url[url.rfind('/') + 1:] + '.pdf'
    url_hash = hashlib.md5(url.encode('utf-8')).hexdigest()
    return PDF_DIR.relative_to(VAR_DIR) / url_hash[:2] / url_hash[2:4] / file_name
