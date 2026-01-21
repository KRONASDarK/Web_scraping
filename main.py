from datetime import datetime, timedelta
from pprint import pprint
import requests
import bs4
import re
from fake_headers import Headers #pycharm подсвечивает красным почему то, но без него в какой то момент перестал работать код


KEYWORDS = ['дизайн', 'фото', 'web', 'python']
headers = Headers(browser='chrome', os='win').generate()
response = requests.get('https://habr.com/ru/articles/', headers=headers)
soup = bs4.BeautifulSoup(response.text, features='lxml')
articles_block = soup.select_one('div.tm-articles-list') # находит блок со всеми новостями
articles_list = articles_block.select('article.tm-articles-list__item') # находит все новости по отдельности
user_article_list = [] # сюда будет записываться результат
for article in articles_list:
    div_header = article.select_one('div.article-snippet') # тут находится вся инфо про новость
    a_header = div_header.select_one('a.tm-title__link')    # заголовок новости
    header = a_header.text.strip()
    tags = div_header.select('a.tm-publication-hub__link') # тут находится теги (под заголовком ключевые фразы)
    k = 0
    hab_tags = ""
    while k < len(tags):                        # записываю все тэги в строку
        hab_tags += tags[k].text.lower() + ' '
        k += 1
    preview = div_header.select('p') # тут текст превью
    all_preview = ""
    for prev in preview:  # записываю все превью в строку
        all_preview += prev.text.lower() + ' '
    for keyword in KEYWORDS:
        pattern = fr"(\s)?{keyword}([\.\,\!\?\-\:\;\*]*)?(\s)" # паттерн что бы искать слово до символьно (исключить фотография например) и если после слова стоит точка или запятая
        match_header = re.search(pattern, header, re.IGNORECASE) # поиск слова в заголовке
        match_tags = re.search(pattern, hab_tags, re.IGNORECASE) # поиск слова в тэгах
        match_preview = re.search(pattern, all_preview, re.IGNORECASE) # поиск слова в превью
        if match_header or match_tags or match_preview: # если слово нашлось
            data = div_header.select_one('time')['title'] # тут находится дата
            pattern = r", "
            repl = r" "
            data = re.sub(pattern, repl, data) # исключаем запятую
            data = datetime.strptime(data, '%Y-%m-%d %H:%M') # перевод из формата строка в дату
            data = data + timedelta(hours=+3) # переход к московскому времени
            data = data.strftime('%Y-%m-%d %H:%M')  # перевод из даты в строку
            link = 'https://habr.com' + a_header.attrs['href'] # формируем ссылку
            news = data + ' - ' + header + ' - ' + link # формируем формат по заданию
            user_article_list.append(news)
if len(user_article_list) > 0:
    pprint(user_article_list)
else:
    print('Нет новостей')
