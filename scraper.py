"""Пример веб-скрейпинга: цитаты с учебного сайта quotes.toscrape.com."""

import csv
from html.parser import HTMLParser
from urllib.request import Request, urlopen

URL = "https://quotes.toscrape.com/"

class QuotesParser(HTMLParser):
	def __init__(self):
		super().__init__()
		self.field = None
		self.buffer = []
		self.quote = ""
		self.rows = []

	def handle_starttag(self, tag, attrs):
		classes = dict(attrs).get("class", "").split()
		if tag == "span" and "text" in classes:
			self.field = "text"
			self.buffer = []
		elif tag == "small" and "author" in classes:
			self.field = "author"
			self.buffer = []

	def handle_data(self, data):
		if self.field:
			self.buffer.append(data)

	def handle_endtag(self, tag):
		if self.field == "text" and tag == "span":
			self.quote = "".join(self.buffer).strip()
			self.field = None
		elif self.field == "author" and tag == "small":
			author = "".join(self.buffer).strip()
			self.rows.append((self.quote, author))
			self.field = None

def main():
	request = Request(URL, headers={"User-Agent": "EducationalScraper/1.0"})
	with urlopen(request, timeout=15) as response:
		html = response.read().decode("utf-8")
	parser = QuotesParser()
	parser.feed(html)
	if not parser.rows:
		raise ValueError("Цитаты не найдены: структура страницы могла измениться")
	with open("quotes.csv", "w", encoding="utf-8", newline="") as output:
		writer = csv.writer(output)
		writer.writerow(["quote", "author"])
		writer.writerows(parser.rows)
	print(f"Сохранено цитат: {len(parser.rows)}. Файл: quotes.csv")

if __name__ == "__main__":
	main()