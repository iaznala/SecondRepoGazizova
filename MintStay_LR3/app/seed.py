from app.db import connect

HOTELS = [('h1','Гостиница «Уфа»',4.7),('h2','Отель «Башкирия»',4.8),('h3','Гостиница «Агидель»',4.5)]
ROOMS = [('r11','h1','Стандарт',2,3900),('r12','h1','Комфорт',4,5100),('r21','h2','Стандарт',2,4600),('r22','h2','Люкс',4,7900),('r31','h3','Стандарт',2,3200)]

def seed_catalog():
    with connect('catalog') as con:
        con.executemany('INSERT OR IGNORE INTO hotels VALUES (?,?,?,?,?,?)', [(i,n,'Уфа','Учебный адрес','Демонстрационные данные',r) for i,n,r in HOTELS])
        con.executemany('INSERT OR IGNORE INTO rooms VALUES (?,?,?,?,?,?)', [(*r,'active') for r in ROOMS])
