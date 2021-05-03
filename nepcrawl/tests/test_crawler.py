from nepcrawl import __version__
from nepcrawl.spiders import nep_spider
from scrapy.crawler import CrawlerProcess
from nepcrawl.settings import FEEDS, OUTPUT_FIELDS, USER_AGENT, VAR_DIR

process = CrawlerProcess({
    'USER_AGENT': USER_AGENT,
    'FEED_FORMAT': 'csv',
    'FEED_URI': VAR_DIR / 'nep-%(year)s.csv',
    'FEED_EXPORT_ENCODING': 'utf8',
    'FEED_EXPORT_FIELDS': OUTPUT_FIELDS
})


def test_version():
    assert __version__ == '0.1.0'


class TestSpider(nep_spider.NEPSpider):
    """ Spider to test.

    """
    name = 'test'

    def parse(self, response, **kwargs):
        for op in response.css('div.views-row'):
            try:
                yield {
                    "Author": op.css('span.author::text').get(),
                    'Text-link':
                    op.css('a[href*=stellungnahme]::attr(href)').get(),
                    'File-link': op.css('a[href*=file]::attr(href)').get()
                }
            except:
                yield {"results": "failed"}


if __name__ == '__main__':
    # process.crawl(TestSpider, year='2015')
    process.crawl(nep_spider.NEPSpider, year='2015')
    process.start()
