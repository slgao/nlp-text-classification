import plac

from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings
from nepcrawl.spiders import nep_spider
from nepcrawl.settings import VAR_DIR


@plac.annotations(
    year=('The year to crawl reports for', 'option', 'y', str, list(nep_spider.PARAMETERS)),
)
def main(year='2019'):
    """
    Crawls opinions from a given year from NEP. You can abort this script and
    restore the crawling process by executing the same command.
    """

    # load settings and update checkpoint directory based on year
    settings = get_project_settings()
    job_persistence_dir = VAR_DIR / f'job-persistence-{year}'
    job_persistence_dir.mkdir(parents=True, exist_ok=True)
    settings.set('JOBDIR', job_persistence_dir)

    # start crawling opinions for a given year
    process = CrawlerProcess(settings)
    process.crawl(nep_spider.NEPSpider, year='2015')
    process.start()


if __name__ == '__main__':
    plac.call(main)
