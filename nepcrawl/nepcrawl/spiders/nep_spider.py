import scrapy

from collections import ChainMap
from itertools import product
from urllib import parse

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
            return

    def parse(self, response, **kwargs):
        yield {
            'test': 2,
            'another': 3
        }
