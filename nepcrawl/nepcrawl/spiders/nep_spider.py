import scrapy

from collections import ChainMap
from itertools import product
from urllib import parse
from nepcrawl.settings import OUTPUT_FIELDS, VAR_DIR
from nepcrawl.utils import url_to_local_file
from pathlib import Path

################################################################################
# NEP-specific URL parameters and their handling
#
# For the crawler, the `get_urls_and_contexts()` generator is most important -
# it yields tuples of (url, context). The context is a dictionary containing
# complementary information about the opinions, which is not present in the UI
################################################################################

# the keywords available for the 2013 archive
KEYWORDS = {
    '42': 'Trassenverlauf',
    '44': 'Energiepolitik_Energiewende',
    '45': 'Dezentrale_Erzeugung',
    '46': 'Erdkabel',
    '47': 'Erneubare_Energien',
    '48': 'Gesundheit_Elektromagn_Felder',
    '49': 'Naturschutz',
    '50': 'Technologien',
    '53': 'Wirtschaftliche_Folgen',
    '56': 'Speicher',
    '86': 'Methodik',
    '90': 'Beteiligungsverfahren',
}

# the parameters available for each archive page of NEP
PARAMETERS = {
    # Structure:
    # year: { url-parameter: tuple of possible values }
    '2019': {
        'organisation': ('org', 'ind'),
    },
    '2017': {
        'organisation': ('org', 'ind'),
    },
    '2015': {
        'version': ('nep', 'o-nep'),
        'organisation': ('org', 'ind'),
    },
    '2014': {
        'version': ('nep', 'o-nep'),
        'organisation': ('org', 'ind'),
    },
    '2013': {
        'version': ('o-nep', 'nep'),
        'organisation': ('1', '0'),
        'tid': tuple(KEYWORDS),
    },
    '2012': {
        # no results for O-NEP
        'version': ('nep', ),
        'organisation': ('org', 'ind'),
    },
}

# the urls of all NEP opinion archives
URLS = {
    '2019':
    'https://www.netzentwicklungsplan.de/de/beteiligung/konsultationsarchiv/stellungnahmen-nep-2030-2019',
    '2017':
    'https://www.netzentwicklungsplan.de/de/beteiligung/konsultationsarchiv/stellungnahmen-nep-o-nep-2030-2017',
    '2015':
    'https://www.netzentwicklungsplan.de/de/beteiligung/konsultationsarchiv/stellungnahmen-nep-o-nep-2015',
    '2014':
    'https://www.netzentwicklungsplan.de/de/beteiligung/konsultationsarchiv/stellungnahmen-2014',
    '2013':
    'https://www.netzentwicklungsplan.de/de/beteiligung/konsultationsarchiv/stellungnahmen-2013',
    '2012':
    'https://www.netzentwicklungsplan.de/de/beteiligung/konsultationsarchiv/stellungnahmen-2012',
}


def get_context(key: str, value: str) -> dict:
    """Retrieves a dictionary describing the context induced by a URL parameter with key=value. e.g. tid=50 means
    the page contains documents classified by the keyword 'Technologien'"""

    if 'organisation' == key:
        return {'is_org': value in ['1', 'org']}
    elif 'version' == key:
        return {'is_onep': value == 'o-nep'}
    elif 'tid' == key:
        return {f'keyword_{KEYWORDS[value]}': True}

    return {}


def get_urls_and_contexts(year):
    """Yields tuples of (url, context) for crawling. The context contains is_org, is_onep and keyword_X
    information for the output CSV"""
    params = PARAMETERS[year]

    # go through all combinations of URL parameters
    for setting in product(*params.values()):
        # get a dictionary or {parameter: setting} for the current combination
        url_params = dict(zip(params, setting))

        # retrieve page url
        url = f'{URLS[year]}?{parse.urlencode(url_params)}'

        # merge all contexts corresponding to ?key=value url parameters
        context = dict(
            ChainMap(*[get_context(k, url_params[k]) for k in url_params]))

        yield url, context


def get_context_from_meta(meta):
    """
    Returns a dictionary containing only the output-relevant fields in the meta
    (i.e. the context from the `get_context()` method.
    """
    return {k: meta[k] for k in meta if k in OUTPUT_FIELDS}


################################################################################
# Crawler
################################################################################


class NEPSpider(scrapy.Spider):
    name = "nep"

    def __init__(self, year=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.year = year if year in PARAMETERS else '2019'

    def start_requests(self):
        for url, context in get_urls_and_contexts(self.year):
            yield scrapy.Request(url=url, callback=self.parse, meta=context)

    def parse(self, response, **kwargs):
        context = get_context_from_meta(response.meta)
        opinion_rows = response.xpath('//div[@class="view-content"]/div[contains(@class, "views-row")]')

        for row in opinion_rows:
            op_id = row.xpath('./@id').extract_first()
            enriched_context = dict(**context, id=op_id)

            details_link = row.xpath(
                './/div[contains(@class, "views-field-field-nep-statement-body")]//a/@href'
            ).extract_first()

            if details_link:
                yield response.follow(details_link, callback=self.parse_details, meta=enriched_context)
            else:
                yield from self._parse_opinion(row, response, enriched_context)

        # go to next page
        next_page = response.xpath('//ul[@class="pager"]/li[@class="pager-next"]/a/@href').extract_first()
        if next_page:
            yield response.follow(next_page, callback=self.parse, meta=context)

    def parse_details(self, response, **kwargs):
        context = get_context_from_meta(response.meta)
        opinion = response.xpath('//div[@class="view-content"]/div[contains(@class, "views-row")]')[0]
        yield from self._parse_opinion(opinion, response, context)

    @classmethod
    def _parse_opinion(cls, opinion, response, context):
        # multiple PDF files are possible
        # extract their urls and compute the hash-based location they should be stored in
        pdf_hrefs = opinion.xpath(
            './/span[contains(@class, "file") and contains(@class, "file-pdf")]/a/@href'
        ).extract()
        pdf_urls = [response.urljoin(pdf) for pdf in pdf_hrefs]
        pdf_locations = [url_to_local_file(url) for url in pdf_urls]

        # extract web content of opinion, if available (details page only)
        web_content = opinion.xpath(
            '//div[contains(@class, "views-field-field-nep-statement-body-anonym")]/div[@class="field-content"]/node()'
        ).extract()

        # download PDFs
        for url, location in zip(pdf_urls, pdf_locations):
            yield scrapy.Request(
                url=url,
                callback=cls.store_pdf,
                meta={'location': location}
            )

        # store opinion
        yield dict(
            **context,
            date=opinion.xpath('.//span[@class="date"]/text()').extract_first(),
            author=opinion.xpath('.//span[@class="author"]/text()').extract_first(),
            web_text=''.join(web_content),
            pdf_url='|'.join(pdf_urls),
            pdf_location='|'.join([str(path) for path in pdf_locations])
        )

    @classmethod
    def store_pdf(cls, response):
        """Stores the PDF from the response in the location given in meta.location"""
        location: Path = VAR_DIR / response.meta['location']
        location.parent.mkdir(parents=True, exist_ok=True)

        with open(location, 'wb') as f:
            f.write(response.body)

