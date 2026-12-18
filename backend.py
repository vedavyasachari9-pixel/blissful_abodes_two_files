#!/usr/bin/env python3
"""Blissful Abodes demo API. Python standard library only; not a production payment/auth system."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
from pathlib import Path
import sqlite3, json, uuid, datetime, re, os

ROOT = Path(__file__).resolve().parent
DB = ROOT / 'blissful_abodes.db'
PORT = int(os.getenv('PORT', '8000'))

SEED = [
('Hyderabad','The Pearl Residency','A calm, contemporary base close to the city’s best food and culture.',4499,4.7,'Breakfast · Pool · Wi-Fi','https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=1100&q=85'),
('Bangalore','Bengaluru Garden House','Leafy garden surroundings and thoughtful comforts in the heart of Bengaluru.',5299,4.8,'Garden · Restaurant · Wi-Fi','https://images.unsplash.com/photo-1571896349842-33c89424de2d?auto=format&fit=crop&w=1100&q=85'),
('Chennai','Marina Bay Suites','An airy coastal escape with warm hospitality and easy beach access.',3899,4.5,'Sea view · Wi-Fi · Dining','https://images.unsplash.com/photo-1578683010236-d716f9a3f461?auto=format&fit=crop&w=1100&q=85'),
('Mumbai','The Bombay Edit','A polished urban hideaway made for exploring the city in style.',7899,4.8,'Rooftop · Gym · Wi-Fi','https://images.unsplash.com/photo-1582719508461-905c673771fd?auto=format&fit=crop&w=1100&q=85'),
('Delhi','Courtyard of Delhi','A welcoming courtyard retreat near the capital’s historic landmarks.',4999,4.6,'Courtyard · Breakfast · Wi-Fi','https://images.unsplash.com/photo-1564501049412-61c2a3083791?auto=format&fit=crop&w=1100&q=85'),
('Goa','Palm & Tide Resort','Slow down by the palms, with a relaxed pool and sun-soaked days.',6999,4.9,'Beach · Pool · Spa','https://images.unsplash.com/photo-1571003123894-1f0594d2b5d9?auto=format&fit=crop&w=1100&q=85'),
('Visakhapatnam','Bayview House Vizag','A breezy stay with sweeping coastal views and local seafood nearby.',4199,4.6,'Ocean view · Restaurant · Wi-Fi','https://images.unsplash.com/photo-1570213489059-0aac6626cade?auto=format&fit=crop&w=1100&q=85'),
('Tirupati','Seshadri Grand','A comfortable, serene base for a memorable Tirupati visit.',3299,4.4,'Shuttle · Family rooms · Wi-Fi','https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?auto=format&fit=crop&w=1100&q=85'),
('Nellore','Riverstone Inn','Easy-going comfort with bright rooms and a welcoming local feel.',2799,4.3,'Parking · Breakfast · Wi-Fi','https://images.unsplash.com/photo-1566665797739-1674de7a421a?auto=format&fit=crop&w=1100&q=85'),
('Vijayawada','Krishna Riverside','A modern riverside stay with spacious rooms and sunset views.',3599,4.5,'River view · Gym · Wi-Fi','https://images.unsplash.com/photo-1590490360182-c33d57733427?auto=format&fit=crop&w=1100&q=85'),
('Hyderabad','Nizam Garden Suites','Elegant details and a peaceful garden just minutes from the action.',6199,4.9,'Pool · Spa · Restaurant','https://images.unsplash.com/photo-1540541338287-41700207dee6?auto=format&fit=crop&w=1100&q=85'),
('Bangalore','The Canopy Bengaluru','A design-forward city stay with a relaxed rooftop lounge.',5799,4.7,'Rooftop · Gym · Café','https://images.unsplash.com/photo-1596394516093-501ba68a0ba6?auto=format&fit=crop&w=1100&q=85'),
('Goa','Casa Solana','Boutique rooms and a sunlit pool tucked among tropical greenery.',8499,4.9,'Pool · Beach · Breakfast','https://images.unsplash.com/photo-1584132967334-10e028bd69f7?auto=format&fit=crop&w=1100&q=85'),
('Mumbai','Harbourlight Hotel','A bright, contemporary stay with easy access to waterfront walks.',9299,4.7,'Harbour view · Dining · Wi-Fi','https://images.unsplash.com/photo-1568084680786-a84f91d1153c?auto=format&fit=crop&w=1100&q=85'),
('Chennai','The Coromandel Stay','Modern coastal hospitality with thoughtful details and local character.',4699,4.6,'Pool · Dining · Wi-Fi','https://images.unsplash.com/photo-1584132967334-10e028bd69f7?auto=format&fit=crop&w=1100&q=85')]

def connect():
    c=sqlite3.connect(DB, timeout=15); c.row_factory=sqlite3.Row; return c

def init_db():
    with connect() as c:
        c.execute('''CREATE TABLE IF NOT EXISTS hotels(id INTEGER PRIMARY KEY, city TEXT, name TEXT, description TEXT, price INTEGER, rating REAL, amenities TEXT, image TEXT, demo INTEGER DEFAULT 1)''')
        c.execute('''CREATE TABLE IF NOT EXISTS bookings(id TEXT PRIMARY KEY, hotel_id INTEGER, guest TEXT, email TEXT, checkin TEXT, checkout TEXT, guests INTEGER, total INTEGER, status TEXT, created TEXT)''')
        if c.execute('SELECT COUNT(*) FROM hotels').fetchone()[0]==0:
            c.executemany('INSERT INTO hotels(city,name,description,price,rating,amenities,image) VALUES(?,?,?,?,?,?,?)', SEED)

def hotel_dict(r):
    d=dict(r); d['amenities']=d['amenities'].split(' · '); d['demo_listing']=True; return d

class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt,*args): print('%s - %s'%(self.address_string(),fmt%args))
    def send_json(self, payload, status=200):
        data=json.dumps(payload).encode(); self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Access-Control-Allow-Origin','*'); self.send_header('Cache-Control','no-store'); self.send_header('Content-Length',str(len(data))); self.end_headers(); self.wfile.write(data)
    def body(self):
        n=int(self.headers.get('Content-Length','0')); return json.loads(self.rfile.read(min(n,100000)))
    def do_OPTIONS(self):
        self.send_response(204); self.send_header('Access-Control-Allow-Origin','*'); self.send_header('Access-Control-Allow-Headers','Content-Type'); self.send_header('Access-Control-Allow-Methods','GET,POST,OPTIONS'); self.end_headers()
    def do_GET(self):
        u=urlparse(self.path); p=u.path; q=parse_qs(u.query)
        try:
            if p=='/' or p=='/index.html':
                data=(ROOT/'frontend.html').read_bytes(); self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Content-Length',str(len(data))); self.end_headers(); self.wfile.write(data); return
            if p=='/api/health': return self.send_json({'ok':True,'service':'Blissful Abodes demo API','database':'SQLite'})
            if p=='/api/hotels':
                sql='SELECT * FROM hotels WHERE 1=1'; args=[]
                city=q.get('destination',[''])[0].strip()
                if city: sql+=' AND (city LIKE ? OR name LIKE ?)'; args += [f'%{city}%',f'%{city}%']
                try:
                    max_price=int(q.get('max_price',['100000'])[0]); sql+=' AND price<=?'; args.append(max_price)
                except ValueError: pass
                try:
                    min_rating=float(q.get('min_rating',['0'])[0]); sql+=' AND rating>=?'; args.append(min_rating)
                except ValueError: pass
                sort=q.get('sort',['recommended'])[0]
                sql += ' ORDER BY '+({'price':'price ASC','rating':'rating DESC','recommended':'rating DESC, price ASC'}.get(sort,'rating DESC, price ASC'))
                with connect() as c: rows=c.execute(sql,args).fetchall()
                return self.send_json({'hotels':[hotel_dict(r) for r in rows],'count':len(rows)})
            m=re.fullmatch(r'/api/hotels/(\d+)',p)
            if m:
                with connect() as c: r=c.execute('SELECT * FROM hotels WHERE id=?',(m.group(1),)).fetchone()
                return self.send_json(hotel_dict(r)) if r else self.send_json({'error':'Hotel not found'},404)
            if p=='/api/bookings':
                email=q.get('email',[''])[0].lower()
                with connect() as c: rows=c.execute('SELECT b.*,h.name hotel_name,h.city FROM bookings b JOIN hotels h ON h.id=b.hotel_id WHERE b.email=? ORDER BY b.created DESC',(email,)).fetchall()
                return self.send_json({'bookings':[dict(x) for x in rows]})
            if p=='/api/recommendations':
                budget=int(q.get('budget',['7000'])[0]); pref=q.get('preference',[''])[0].lower(); destination=q.get('destination',[''])[0].lower()
                with connect() as c: rows=c.execute('SELECT * FROM hotels WHERE price<=? AND (?="" OR lower(city) LIKE ? OR lower(amenities) LIKE ?) ORDER BY rating DESC LIMIT 6',(budget,destination,f'%{destination}%',f'%{pref}%')).fetchall()
                return self.send_json({'recommendations':[hotel_dict(x) for x in rows], 'note':'Rule-based demo recommendations; no external AI service is connected.'})
            return self.send_json({'error':'Endpoint not found'},404)
        except Exception as e: return self.send_json({'error':str(e)},500)
    def do_POST(self):
        p=urlparse(self.path).path
        try:
            data=self.body()
            if p=='/api/bookings':
                hotel_id=int(data.get('hotel_id')); guest=str(data.get('guest','')).strip(); email=str(data.get('email','')).strip().lower(); start=data.get('checkin',''); end=data.get('checkout',''); guests=max(1,int(data.get('guests',1)))
                if len(guest)<2 or not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+',email): return self.send_json({'error':'Enter a guest name and valid email address.'},400)
                try: a=datetime.date.fromisoformat(start); b=datetime.date.fromisoformat(end)
                except ValueError: return self.send_json({'error':'Choose valid check-in and check-out dates.'},400)
                if a<datetime.date.today() or b<=a: return self.send_json({'error':'Check-in must be today or later; check-out must be after check-in.'},400)
                with connect() as c:
                    c.execute('BEGIN IMMEDIATE')
                    h=c.execute('SELECT * FROM hotels WHERE id=?',(hotel_id,)).fetchone()
                    if not h: c.rollback(); return self.send_json({'error':'Hotel not found'},404)
                    collision=c.execute("SELECT 1 FROM bookings WHERE hotel_id=? AND status='Confirmed' AND checkin < ? AND checkout > ?",(hotel_id,end,start)).fetchone()
                    if collision: c.rollback(); return self.send_json({'error':'Sorry, this demo hotel is unavailable for those dates.'},409)
                    nights=(b-a).days; bid='BA-'+uuid.uuid4().hex[:8].upper(); total=h['price']*nights
                    c.execute('INSERT INTO bookings VALUES(?,?,?,?,?,?,?,?,?,?)',(bid,hotel_id,guest,email,start,end,guests,total,'Confirmed',datetime.datetime.utcnow().isoformat(timespec='seconds')+'Z'))
                return self.send_json({'booking':{'id':bid,'hotel_name':h['name'],'city':h['city'],'guest':guest,'email':email,'checkin':start,'checkout':end,'nights':nights,'guests':guests,'total':total,'status':'Confirmed','payment_status':'Demo only — no payment collected'}},201)
            if p=='/api/ai/assistant':
                question=str(data.get('message','')).lower()
                answer=('This is a demo booking assistant. You can search destinations, compare nightly prices and ratings, and create a demo reservation. No real payment is taken.' if question else 'Hello! Tell me your destination, budget, or travel dates and I can help you explore demo stays.')
                return self.send_json({'answer':answer,'mode':'rule-based demo'})
            return self.send_json({'error':'Endpoint not found'},404)
        except (ValueError,TypeError,KeyError) as e: return self.send_json({'error':'Invalid request data: '+str(e)},400)
        except Exception as e: return self.send_json({'error':str(e)},500)

if __name__=='__main__':
    init_db(); print(f'Blissful Abodes demo running at http://localhost:{PORT}'); ThreadingHTTPServer(('0.0.0.0',PORT),Handler).serve_forever()
