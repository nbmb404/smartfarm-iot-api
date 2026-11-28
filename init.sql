CREATE TABLE farms (
    id         SERIAL PRIMARY KEY,
    name       TEXT NOT NULL,
    location   TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE devices (
    id         SERIAL PRIMARY KEY,
    farm_id    INTEGER REFERENCES farms(id),
    name       TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE sensor_data (
    id         SERIAL PRIMARY KEY,
    device_id  INTEGER REFERENCES devices(id),
    temp       FLOAT,
    humidity   FLOAT,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE alerts (
    id         SERIAL PRIMARY KEY,
    message    TEXT,
    temp       FLOAT,
    humidity   FLOAT,
    created_at TIMESTAMP DEFAULT NOW()
);