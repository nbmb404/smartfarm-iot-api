CREATE TABLE IF NOT EXISTS farms (
    id         SERIAL PRIMARY KEY,
    name       TEXT NOT NULL,
    location   TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS devices (
    id         SERIAL PRIMARY KEY,
    farm_id    INTEGER REFERENCES farms(id),
    name       TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

ALTER TABLE sensor_data ADD COLUMN IF NOT EXISTS device_id INTEGER REFERENCES devices(id);