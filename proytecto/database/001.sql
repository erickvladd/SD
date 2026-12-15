CREATE TABLE users (
 name text PRIMARY KEY, password text NOT NULL,
 role text NOT NULL CHECK(role IN ('solicitante','agente','coordinador')),
 active boolean NOT NULL DEFAULT true
);
CREATE TABLE sessions (
 digest text PRIMARY KEY, username text REFERENCES users NOT NULL,
 expires timestamptz DEFAULT now()+interval '8 hours'
);
CREATE TABLE tickets (
 folio text PRIMARY KEY, owner text REFERENCES users NOT NULL, agent text REFERENCES users,
 title text NOT NULL, description text NOT NULL, location text NOT NULL,
 status text DEFAULT 'Abierto' NOT NULL CHECK(status IN ('Abierto','Asignado','En atención','Resuelto')),
 solution text, created timestamptz DEFAULT now(),
 CHECK ((status='Resuelto')=(solution IS NOT NULL)),
 CHECK ((status='Abierto')=(agent IS NULL))
);
CREATE INDEX ON tickets(owner,created);
CREATE INDEX ON tickets(agent);
CREATE TABLE history (
 id bigserial, folio text REFERENCES tickets NOT NULL, actor text REFERENCES users NOT NULL,
 previous text, status text NOT NULL, agent text REFERENCES users, note text NOT NULL,
 at timestamptz DEFAULT clock_timestamp(), PRIMARY KEY(folio,id)
) PARTITION BY HASH(folio);
CREATE TABLE h0 PARTITION OF history FOR VALUES WITH (MODULUS 2,REMAINDER 0);
CREATE TABLE h1 PARTITION OF history FOR VALUES WITH (MODULUS 2,REMAINDER 1);
CREATE TABLE outbox (
 folio text PRIMARY KEY REFERENCES tickets, recipient text REFERENCES users NOT NULL,
 queued timestamptz DEFAULT clock_timestamp(), delivered boolean DEFAULT false
);
CREATE INDEX ON outbox(queued) WHERE NOT delivered;
CREATE TABLE notices (
 folio text PRIMARY KEY REFERENCES outbox, recipient text REFERENCES users NOT NULL,
 at timestamptz DEFAULT clock_timestamp()
);
CREATE INDEX ON notices(recipient);
