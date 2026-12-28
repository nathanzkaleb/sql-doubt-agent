import random, sqlite3
from pathlib import Path
Path("data").mkdir(exist_ok=True)
Path("data/demo.sqlite").unlink(missing_ok=True)
rng = random.Random(7)
con = sqlite3.connect("data/demo.sqlite")
con.executescript("""create table customers(id integer primary key, name text, region text);
create table products(id integer primary key, name text, category text, price real);
create table orders(id integer primary key, customer_id int references customers, product_id int references products,
 quantity int, order_date text, status text /* completed or refunded */);""")
con.executemany("insert into customers values(?,?,?)", [(i, f"Customer {i}", rng.choice(["North","South","East","West"])) for i in range(1, 41)])
items = [("Laptop","Electronics",900),("Phone","Electronics",600),("Desk","Furniture",220),("Chair","Furniture",130),("Notebook","Stationery",4)]
con.executemany("insert into products values(?,?,?,?)", [(i, *p) for i, p in enumerate(items, 1)])
con.executemany("insert into orders values(?,?,?,?,?,?)", [(i, rng.randint(1,40), rng.randint(1,5), rng.randint(1,5),
    f"2026-{rng.randint(1,11):02}-{rng.randint(1,28):02}", "refunded" if rng.random()<.1 else "completed") for i in range(1, 301)])
con.commit()
