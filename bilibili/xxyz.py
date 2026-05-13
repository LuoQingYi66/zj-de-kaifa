#自动化数据爬虫
from DrissionPage import ChromiumPage

dp = ChromiumPage()

dp.get('https://www.xxyz.com/')


dp.listen