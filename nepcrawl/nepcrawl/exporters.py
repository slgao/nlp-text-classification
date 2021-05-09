from scrapy.exporters import CsvItemExporter


class HeadlessCsvItemExporter(CsvItemExporter):
    """Customized CsvItemExporter which doesn't include headers for non-empty output files."""

    def __init__(self, file, *args, **kwargs):
        # don't include headers for non-empty output files
        if file.tell() > 0:
            kwargs['include_headers_line'] = False

        super().__init__(file, *args, **kwargs)
