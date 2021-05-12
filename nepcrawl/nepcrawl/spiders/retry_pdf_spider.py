import scrapy
import pandas as pd

from nepcrawl.settings import VAR_DIR
from pathlib import Path
from nepcrawl.spiders.nep_spider import PARAMETERS, NEPSpider
from tqdm import tqdm


class PDFRetrySpider(scrapy.Spider):
    """Goes through all PDFs and re-crawls missing ones"""
    name = "retry-pdf"

    def __init__(self, year=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.year = year if year in PARAMETERS else '2019'

    def start_requests(self):
        out_file = str(VAR_DIR / f'nep-{self.year}.csv')
        df = pd.read_csv(out_file)

        for i, row in tqdm(df.iterrows(), total=len(df)):
            url = row['pdf_url']
            pdf = Path(row['pdf_location']) if pd.notna(url) else None

            if pdf and not (VAR_DIR / pdf).exists():
                yield scrapy.Request(
                    url=url,
                    callback=NEPSpider.store_pdf,
                    meta={'location': pdf}
                )

    def parse(self, response, **kwargs):
        pass
