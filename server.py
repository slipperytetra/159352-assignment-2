"""

    Corey Smith (20006140)
    Assignment 2 - 159.352

"""
import http.server
import urllib.parse
from datetime import datetime, timedelta
import _thread
import json
from socketserver import ThreadingMixIn
import sqlite3
import uuid

sessions = {}

def gobble_file(filename, mode='r'):
    with open(filename, mode) as fin:
        content = fin.read()
    return content

def add_user(title, firstname, lastname, gender, email):
    conn = sqlite3.connect('airport.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM Users WHERE email = ?", (email,))
    result = cursor.fetchone()

    if result:
        conn.close()
        conn.close()
        return False

    cursor.execute("""
        INSERT INTO Users (title, first, last, gender, email)
        VALUES (?, ?, ?, ?, ?)
    """, (title, firstname, lastname, gender, email))

    conn.commit()
    conn.close()
    return True

def create_session(user_data):
    session_id = str(uuid.uuid4())
    sessions[session_id] = user_data
    return session_id

def get_session(headers):
    cookies = headers.get('Cookie')
    if not cookies:
        return None
    cookies = dict(c.split("=") for c in cookies.split("; "))
    session_id = cookies.get("session_id")
    return sessions.get(session_id)

def get_session_id(headers):
    cookies = headers.get('Cookie')
    if not cookies:
        return None
    cookies = dict(c.strip().split("=", 1) for c in cookies.split(";"))
    return cookies.get("session_id")

def get_user_by_email(email):
    conn = sqlite3.connect('airport.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM Users WHERE email = ?", (email,))
    result = cursor.fetchone()

    conn.close()

    return result is not None

def get_airport_names():
    conn = sqlite3.connect('airport.db')
    cursor = conn.cursor()

    cursor.execute("SELECT name FROM Airports")
    results = cursor.fetchall()

    conn.close()

    return [row[0] for row in results]

def get_airport_by_name(name):
    conn = sqlite3.connect('airport.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM Airports WHERE name = ?", (name,))
    result = cursor.fetchone()

    conn.close()

    return result

def get_available_destinations(to_id):
    conn = sqlite3.connect('airport.db')
    cursor = conn.cursor()
    cursor.execute("""
        SELECT A.id, A.name
        FROM Routes R
        JOIN Airports A ON R.originID = A.id
        WHERE R.destinationID = ?
    """, (to_id,))
    results = cursor.fetchall()
    conn.close()

    return [{"id": row[0], "name": row[1]} for row in results]

def fetch_bookings_search(self):
    print("Fetching bookings search")
    booking = fetch_page(self, 'html/book.html')
    booking = booking.decode('utf-8')

    airport_names = get_airport_names()
    bookings_result = ""

    print("Searching for names (from)")
    if airport_names is not None:
        for name in airport_names:
            id = get_airport_by_name(name)[0]
            print(name)

            bookings_result += f'''
            <option value="{id}">{name}</option>
        '''

    booking = booking.replace("<!-- BOOK_FROM_ITEMS -->", bookings_result)

    return booking


def get_available_flights(origin_id, destination_id, start_date_str):
    conn = sqlite3.connect('airport.db')
    cursor = conn.cursor()

    start_date = datetime.strptime(start_date_str, "%Y-%m-%d")

    cursor.execute('''
        SELECT id, planeID FROM Routes
        WHERE originID = ? AND destinationID = ?
    ''', (origin_id, destination_id))
    routes = cursor.fetchall()

    results = []

    for route_id, plane_id in routes:
        cursor.execute('''
            SELECT dayOfWeek, departTime FROM FlightSchedules
            WHERE routeID = ?
        ''', (route_id,))
        schedules = cursor.fetchall()

        for day_offset in range(8):
            date = start_date + timedelta(days=day_offset)
            weekday = str(date.weekday())

            for dayOfWeek, departTime in schedules:
                days = [d.strip() for d in dayOfWeek.split(",")]

                if weekday in days:
                    cursor.execute('SELECT name, model FROM Planes WHERE id = ?', (plane_id,))
                    plane = cursor.fetchone()

                    results.append({
                        'date': date.strftime("%Y-%m-%d"),
                        'time': departTime,
                        'plane_name': plane[0],
                        'plane_model': plane[1]
                    })

    conn.close()
    return results

def fetch_nav_bar(self):
    navbar = fetch_page(self, 'html/navbar.html')
    navbar = navbar.decode('utf-8')

    if get_session(self.headers) is not None:
        conn = sqlite3.connect('airport.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM Users WHERE email = ?", (get_session(self.headers)['email'],))
        result = cursor.fetchone()

        conn.close()
        firstname = result['first']
        lastname = result['last']

        navbar_right = f'''
            <span>Welcome, {firstname} {lastname}</span>
            <a href="/logout">Logout</a>
        '''
    else:
        navbar_right = '''
            <a href="/login">Login</a>
            <a href="/register">Register</a>
        '''

    navbar = navbar.replace("<!-- NAVBAR_RIGHT_CONTENT -->", navbar_right)
    return navbar

def fetch_page(self, filename):
    self.send_response(200)
    if filename.endswith('.html'):
        self.send_header('Content-type', 'text/html')
    if filename.endswith('.css'):
        self.send_header('Content-type', 'text/css')
    if filename.endswith('.json'):
        self.send_header('Content-type', 'text/css')
    if filename.endswith('.jpg'):
        self.send_header('Content-type', 'application/json')
        return gobble_file(filename, 'rb')
    if filename.endswith('.png'):
        self.send_header('Content-type', 'image/png')
        return gobble_file(filename, 'rb')
    return gobble_file(filename).encode()


class MyHandler(http.server.BaseHTTPRequestHandler):
    def do_AUTHHEAD(self):
        self.send_response(401)
        self.send_header('WWW-Authenticate', 'Basic realm="Psych App"')
        self.send_header('Content-type', 'text/html')
        self.end_headers()

    def do_GET(self):
        filename = self.path.strip('/')
        print('GET:', filename, _thread.get_native_id())
        content = ""
        if len(filename) == 0:
            content = fetch_nav_bar(self).encode('utf-8')
            content += fetch_page(self, 'html/index.html')
        elif filename == 'book':
            if not get_session(self.headers) is not None:
                print("User not logged in to redirecting to login page")
                self.send_response(302)
                self.send_header("Location", "/login")
                self.end_headers()
                return

            print("User logged in, load booking page")
            content = fetch_nav_bar(self).encode('utf-8')
            content += fetch_bookings_search(self).encode('utf-8')
        elif filename == 'login':
            if get_session(self.headers) is not None:
                self.send_response(302)
                self.send_header("Location", "/")
            content = fetch_nav_bar(self).encode('utf-8')
            content += fetch_page(self, 'html/login.html')
        elif filename == 'logout':
            session_id = get_session_id(self.headers)
            if session_id in sessions:
                del sessions[session_id]
            self.send_response(302)
            self.send_header("Location", "/login")
            self.send_header("Set-Cookie", "session_id=deleted; Max-Age=0; Path=/")
            self.end_headers()
        elif filename == 'register':
            if get_session(self.headers) is not None:
                self.send_response(302)
                self.send_header("Location", "/")
            content = fetch_nav_bar(self).encode('utf-8')
            content += fetch_page(self, 'html/register.html')
        elif filename.endswith('.css'):
            content = fetch_page(self, 'html/' + filename)
        elif filename.endswith('.png'):
            content = fetch_page(self, filename)
        else:
            try:
                content = fetch_page(self, filename)
            except FileNotFoundError:
                self.send_response(404)
                self.send_header('Content-type', 'text/html')
                content = f'<h1>404 NOT FOUND</h1>Page <i>{filename}</i> does not exist<br>Return <a href="/">home</a>'.encode()

        self.end_headers()
        self.wfile.write(content)

    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        body = self.rfile.read(content_length).decode('utf-8')
        data = json.loads(body)
        message = data['message']
        print("Message:", message)

        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        response = {'status': 'ok', 'messageReceived': message}
        self.wfile.write(json.dumps(response).encode('utf-8'))


        print("Path: " + self.path)
        if self.path == "/login":
            content_length = int(self.headers['Content-Length'])
            body = self.rfile.read(content_length).decode('utf-8')
            form_data = urllib.parse.parse_qs(body)
            email = form_data.get('email', [''])[0]
            client_data = {'email': email, 'book_from_id': 0, 'book_to_id': 0, 'book_date': "", 'book_tickets': 0}
            print("Checking database for email " + email + "...")
            if get_user_by_email(email):
                print("Found: " + email)
                session_id = create_session(client_data)

                self.send_response(200)
                self.send_header("Content-Type", "text/plain")
                self.send_header("Set-Cookie", f"session_id={session_id}; HttpOnly; Path=/")
                self.send_header("Location", "/book")
                self.end_headers()
                self.wfile.write(b"OK")
            else:
                print("Email not found.")
                self.send_response(200)
                self.send_header("Content-Type", "text/plain")
                self.end_headers()
                self.wfile.write(b"Email not found. Please register first.")
        elif self.path == "/register":
            content_length = int(self.headers['Content-Length'])
            body = self.rfile.read(content_length).decode('utf-8')
            form_data = urllib.parse.parse_qs(body)
            email = form_data.get('email', [''])[0]

            print("Checking if email already exists " + email + "...")
            if get_user_by_email(email) is False:
                print("Not found: " + email)
                title = form_data.get('title', [''])[0]
                firstname = form_data.get('firstname', [''])[0]
                lastname = form_data.get('lastname', [''])[0]
                gender = form_data.get('gender', [''])[0]
                add_user(title, firstname, lastname, gender, email)
                self.send_response(200)
                self.send_header("Content-Type", "text/plain")
                self.end_headers()
                self.wfile.write(b"OK")
            else:
                print("User already exists.")
                self.send_response(200)
                self.send_header("Content-Type", "text/plain")
                self.end_headers()
                self.wfile.write(b"This email is already registered. Please login.")
        elif self.path == "/available_dest":
            content_length = int(self.headers['Content-Length'])
            body = self.rfile.read(content_length).decode('utf-8')
            form_data = urllib.parse.parse_qs(body)
            fromdest = form_data.get('from', [''])[0]
            if fromdest != '':
                session_id = get_session(self.headers)
                session_id['book_from_id'] = int(fromdest)
                print("Possible destinations given (" + fromdest + "):")
                destinations = get_available_destinations(fromdest)
                print(destinations)
            else:
                print("Possible destinations given (" + fromdest + "):")
                destinations = []
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(destinations).encode())
        elif self.path == "/search":
            print("Searching...")
            content_length = int(self.headers['Content-Length'])
            body = self.rfile.read(content_length).decode('utf-8')
            form_data = urllib.parse.parse_qs(body)
            session_id = get_session(self.headers)
            session_id['book_from_id'] = form_data.get('from', [''])[0]
            session_id['book_to_id'] = form_data.get('to', [''])[0]
            session_id['book_date'] = form_data.get('date', [''])[0]
            session_id['book_tickets'] = int(form_data.get('tickets', [''])[0])

            print(session_id)
            print("Available flights:")
            flights = get_available_flights(session_id['book_from_id'], session_id['book_to_id'], session_id['book_date'])
            print(flights)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(flights).encode())
        elif self.path == "/book":
            # Ran out of time.
            print('--------------------------------------------------------------')
        else:
            resp = '<html><p>Not all data can be found</p><br>Return <a href="/">home</a></html>'

            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()

            self.wfile.write(resp.encode())
            print('--------------------------------------------------------------')


class ThreadedHTTPServer(ThreadingMixIn, http.server.HTTPServer):
    """Handle requests in a separate thread."""


def main(port):
    webServer = ThreadedHTTPServer(('', port), MyHandler)
    webServer.serve_forever()


if __name__ == '__main__':
    port = 8000
    main(port)