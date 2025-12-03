import json
import scrapy
from scrapy.crawler import CrawlerProcess
from urllib.parse import urljoin


class TestWorldometerSpider(scrapy.Spider):
    name = "birmarket"
    allowed_domains = ["birmarket.az"]
    start_urls = ["https://birmarket.az/categories/258-etriyyat"]

    bad_pages = []   # statusu 200 olmayanlar

    def start_requests(self):
        for url in self.start_urls:
            yield scrapy.Request(
                url,
                callback=self.parse,
                errback=self.err_handler,
                dont_filter=True
            )

    def parse(self, response):

        # ❌ statusu 200 olmayanlar
        if response.status != 200:
            self.bad_pages.append({
                "url": response.url,
                "status": response.status
            })
            return

        # ✔️ məhsul linkləri
        title = response.xpath('//div[@class="MPProductsListBanners"]//a/@href').getall()
        title = [urljoin(response.url, t) for t in title]

        yield {"links": title, "page": response.url}

        # ✔️ pagination
        next_page = response.xpath('//li[@class="MPProductPagination-PageItem Next"]//a/@href').get()
        if next_page:
            next_page = urljoin(response.url, next_page)
            yield scrapy.Request(
                next_page,
                callback=self.parse,
                errback=self.err_handler,
                dont_filter=True
            )

    def err_handler(self, failure):
        """404, 500, timeout səhifələr burada tutulur"""
        request = failure.request

        self.bad_pages.append({
            "url": request.url,
            "error": str(failure.value)
        })

    def closed(self, reason):
        """Spider bitəndə pis səhifələri JSON-da yazır"""
        with open("badrequests_test6.json", "w", encoding="utf-8") as f:
            json.dump(self.bad_pages, f, indent=4, ensure_ascii=False)

        self.log(f"Saved {len(self.bad_pages)} bad pages → badrequests.json")
if __name__ == "__main__":
    process = CrawlerProcess(settings={
        "USER_AGENT": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "ROBOTSTXT_OBEY": False,
        "FEED_FORMAT": "json",
        "FEED_URI": "products_test6.json"
    })
    process.crawl(TestWorldometerSpider)
    process.start()
