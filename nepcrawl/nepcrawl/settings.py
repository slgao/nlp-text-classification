################################################################################
# Dynamic variables
################################################################################

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
VAR_DIR = BASE_DIR / 'var'
PDF_DIR = VAR_DIR / 'pdf'
# This is a scrapy parameter, defining a job persistence directory. It allows
# crawling to continue from where it was last interrupted.
# TODO: parameter should somehow be year specific, perhaps it's easiest with another
# shell script, scrapy doesn't support dynamic parameters.
JOBDIR = VAR_DIR / 'job-persistence'

# make sure directories exist
for d in [VAR_DIR, PDF_DIR, JOBDIR]:
    d.mkdir(exist_ok=True, parents=True)

################################################################################
# Scrapy settings for nepcrawl project
#
# For simplicity, this file contains only settings considered important or
# commonly used. You can find more settings consulting the documentation:
#
#     https://docs.scrapy.org/en/latest/topics/settings.html
#     https://docs.scrapy.org/en/latest/topics/downloader-middleware.html
#     https://docs.scrapy.org/en/latest/topics/spider-middleware.html
################################################################################

BOT_NAME = 'nepcrawl'

SPIDER_MODULES = ['nepcrawl.spiders']
NEWSPIDER_MODULE = 'nepcrawl.spiders'


# Crawl responsibly by identifying yourself (and your website) on the user-agent
USER_AGENT = 'FU Berlin, Software Project Corporate Semantic Web, in cooperation with Fraunhofer FOKUS <boyan.hristov@fu-berlin.de>'

# Obey robots.txt rules
ROBOTSTXT_OBEY = True

# Configure maximum concurrent requests performed by Scrapy (default: 16)
CONCURRENT_REQUESTS = 1

# Configure a delay for requests for the same website (default: 0)
# See https://docs.scrapy.org/en/latest/topics/settings.html#download-delay
# See also autothrottle settings and docs
DOWNLOAD_DELAY = 3
# The download delay setting will honor only one of:
#CONCURRENT_REQUESTS_PER_DOMAIN = 16
#CONCURRENT_REQUESTS_PER_IP = 16

# Disable cookies (enabled by default)
COOKIES_ENABLED = False

# Disable Telnet Console (enabled by default)
#TELNETCONSOLE_ENABLED = False

# Override the default request headers:
#DEFAULT_REQUEST_HEADERS = {
#   'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
#   'Accept-Language': 'en',
#}

# Enable or disable spider middlewares
# See https://docs.scrapy.org/en/latest/topics/spider-middleware.html
#SPIDER_MIDDLEWARES = {
#    'nepcrawl.middlewares.NepcrawlSpiderMiddleware': 543,
#}

# Enable or disable downloader middlewares
# See https://docs.scrapy.org/en/latest/topics/downloader-middleware.html
#DOWNLOADER_MIDDLEWARES = {
#    'nepcrawl.middlewares.NepcrawlDownloaderMiddleware': 543,
#}

# Enable or disable extensions
# See https://docs.scrapy.org/en/latest/topics/extensions.html
#EXTENSIONS = {
#    'scrapy.extensions.telnet.TelnetConsole': None,
#}

# Configure item pipelines
# See https://docs.scrapy.org/en/latest/topics/item-pipeline.html
#ITEM_PIPELINES = {
#    'nepcrawl.pipelines.NepcrawlPipeline': 300,
#}

# Enable and configure the AutoThrottle extension (disabled by default)
# See https://docs.scrapy.org/en/latest/topics/autothrottle.html
#AUTOTHROTTLE_ENABLED = True
# The initial download delay
#AUTOTHROTTLE_START_DELAY = 5
# The maximum download delay to be set in case of high latencies
#AUTOTHROTTLE_MAX_DELAY = 60
# The average number of requests Scrapy should be sending in parallel to
# each remote server
#AUTOTHROTTLE_TARGET_CONCURRENCY = 1.0
# Enable showing throttling stats for every response received:
#AUTOTHROTTLE_DEBUG = False

# Enable and configure HTTP caching (disabled by default)
# See https://docs.scrapy.org/en/latest/topics/downloader-middleware.html#httpcache-middleware-settings
#HTTPCACHE_ENABLED = True
#HTTPCACHE_EXPIRATION_SECS = 0
#HTTPCACHE_DIR = 'httpcache'
#HTTPCACHE_IGNORE_HTTP_CODES = []
#HTTPCACHE_STORAGE = 'scrapy.extensions.httpcache.FilesystemCacheStorage'

# Configure logging
LOG_FILE = VAR_DIR / 'crawler.log'

# Output in CSV format
OUTPUT_FIELDS = [
    'id',
    'date',
    'author',
    'is_org',
    'is_onep',
    'pdf_url',
    'pdf_location',
    # placeholder for later to-be-extracted PDF text
    'pdf_text',
    'web_text',
    # keywords for 2013
    'keyword_Trassenverlauf',
    'keyword_Energiepolitik_Energiewende',
    'keyword_Dezentrale_Erzeugung',
    'keyword_Erdkabel',
    'keyword_Erneubare_Energien',
    'keyword_Gesundheit_Elektromagn_Felder',
    'keyword_Naturschutz',
    'keyword_Technologien',
    'keyword_Wirtschaftliche_Folgen',
    'keyword_Speicher',
    'keyword_Methodik',
    'keyword_Beteiligungsverfahren',
]
FEEDS = {
    VAR_DIR / 'nep-%(year)s.csv': {
        'format': 'csv',
        'fields': OUTPUT_FIELDS
    }
}
FEED_EXPORTERS = {
    'csv': 'nepcrawl.exporters.HeadlessCsvItemExporter',
}
