import sqlite3

conn = sqlite3.connect('airport.db')

# Table of destinations available
conn.execute('''
CREATE TABLE Airports (
    id  INTEGER  NOT NULL,
    name     CHAR(50) NOT NULL,
    code     CHAR(4) NOT NULL,
    country     CHAR(50) NOT NULL,
    PRIMARY KEY (id)
)''')
conn.executemany('INSERT INTO Airports VALUES (?, ?, ?, ?)', [
    (1, 'Dairy Flat Airport', 'NZNE', 'New Zealand'),
    (2, 'Melbourne Airport', 'YMML', 'Australia'),
    (3, 'Rotorua Airport', 'NZRO', 'New Zealand'),
    (4, 'Claris Airport', 'NZCI', 'New Zealand'),
    (5, 'Tuuta Airport', 'NZGB', 'New Zealand'),
    (6, 'Lake Tekapo Airport', 'NZTL', 'New Zealand')
])

# Table of planes available
conn.execute('''
CREATE TABLE Planes (
    id  INTEGER   NOT NULL,
    name     CHAR(50) NOT NULL,
    model     CHAR(4) NOT NULL,
    max_seats     INTEGER NOT NULL,
    PRIMARY KEY (id)
)''')
conn.executemany('INSERT INTO Planes VALUES (?, ?, ?, ?)', [
    (1, 'SyberJet', 'SJ30i', 6),
    (2, 'Cirrus', 'SF50-1', 4),
    (3, 'Cirrus', 'SF50-2', 4),
    (4, 'HondaJet', 'Elite-1', 5),
    (5, 'HondaJet', 'Elite-2', 5)
])

# Table of routes
conn.execute('''
CREATE TABLE Routes (
    id  INTEGER     NOT NULL,
    originID     INTEGER NOT NULL,
    destinationID     INTEGER NOT NULL,
    planeID     INTEGER NOT NULL,
    PRIMARY KEY (id)
)''')
conn.executemany('INSERT INTO Routes VALUES (?, ?, ?, ?)', [
    (1, 1, 2, 1), # DF to Melbourne via SyberJet
    (2, 2, 1, 2), # Melbourne to DF via SyberJet
    (3, 1, 3, 2), # DF to Rotorua via Cirrus-1
    (4, 3, 1, 2), # Rotorua to DF via Cirrus-1
    (5, 1, 4, 3), # DF to Claris via Cirrus-2
    (6, 4, 1, 3), # Claris to DF via Cirrus-2
    (7, 1, 5, 4), # DF to Tuuta via HondaJet-1
    (8, 5, 1, 4), # Tuuta to DF via HondaJet-1
    (9, 1, 6, 5), # DF to Tekapo via HondaJet-2
    (10, 6, 1, 5) # Tekapo to DF via HondaJet-2
])

# Table of flight schedules
conn.execute('''
CREATE TABLE FlightSchedules (
    id      INTEGER NOT NULL,
    routeID     INTEGER NOT NULL,
    dayOfWeek     CHAR(10) NOT NULL,
    departTime     CHAR(25) NOT NULL,
    PRIMARY KEY (id)
)''')
conn.executemany('INSERT INTO FlightSchedules VALUES (?, ?, ?, ?)', [
    (1, 1, '5', '10:30'),
    (2, 2, '6', '15:30'),

    (3, 3, '0', '06:00'),
    (4, 3, '1', '06:00'),
    (5, 3, '2', '06:00'),
    (6, 3, '3', '06:00'),
    (7, 3, '4', '06:00'),

    (8, 4, '0', '07:30'),
    (9, 4, '1', '07:30'),
    (10, 4, '2', '07:30'),
    (11, 4, '3', '07:30'),
    (12, 4, '4', '07:30'),

    (13, 3, '0', '16:00'),
    (14, 3, '1', '16:00'),
    (15, 3, '2', '16:00'),
    (16, 3, '3', '16:00'),
    (17, 3, '4', '16:00'),

    (18, 4, '0', '17:30'),
    (19, 4, '1', '17:30'),
    (20, 4, '2', '17:30'),
    (21, 4, '3', '17:30'),
    (22, 4, '4', '17:30'),

    (23, 5, '0,2,4', '09:00'),
    (24, 6, '1,3,5', '09:00'),
    (25, 7, '1,4', '08:00'),
    (26, 8, '2,5', '09:00'),
    (27, 9, '0', '07:00'),
    (28, 10, '1', '08:00')
])

# Table of users
conn.execute('''
CREATE TABLE Users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title     CHAR(16) NOT NULL,
    first     CHAR(50) NOT NULL,
    last     CHAR(50) NOT NULL,
    gender     CHAR(50) NOT NULL,
    email     CHAR(50) NOT NULL
)''')
conn.executemany('INSERT INTO Users VALUES (?, ?, ?, ?, ?, ?)', [
    (1, 'Mr', 'Corey', 'Smith', 'Male', '20006140@massey.ac.nz')
])

# Table of user bookings
conn.execute('''
CREATE TABLE UserBookings (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    userID      INTEGER NOT NULL,
    reference       CHAR(8) NOT NULL,
    flightScheduleID        INTEGER NOT NULL,
    day         INTEGER NOT NULL,
    month       INTEGER NOT NULL,
    year        INTEGER NOT NULL,
    seats_booked         INTEGER NOT NULL
)''')
conn.executemany('INSERT INTO UserBookings VALUES (?, ?, ?, ?, ?, ?, ?, ?)', [
    (1, 1, '1', '5', 29, 11, 2026, 1)
])

conn.commit()
conn.close()
