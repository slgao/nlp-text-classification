from nepcrawl import __version__
from nepcrawl.spiders import nep_spider
from scrapy.crawler import CrawlerProcess

process = CrawlerProcess({
    'USER_AGENT': 'Mozilla/4.0 (compatible; MSIE 7.0; Windows NT 5.1)',
    'FEED_URI': 'file:///tmp/export.json',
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
    process.crawl(TestSpider)
    process.start()
