SELECT pg_is_in_recovery() AS replica;
SELECT tableoid::regclass, count(*) FROM history GROUP BY 1;
SELECT count(*) AS missing_events FROM tickets t LEFT JOIN outbox o USING(folio)
 WHERE t.status='Resuelto' AND (o.folio IS NULL OR o.recipient<>t.owner);
SELECT count(*) AS wrong_recipient FROM notices n JOIN tickets t USING(folio) WHERE n.recipient<>t.owner;
SELECT count(*),md5(string_agg(row_to_json(t)::text,',' ORDER BY folio)) AS checksum FROM tickets t;
SELECT count(*),md5(string_agg(row_to_json(h)::text,',' ORDER BY id)) AS checksum FROM history h;
SELECT count(*),md5(string_agg(row_to_json(n)::text,',' ORDER BY folio)) AS checksum FROM notices n;
EXPLAIN SELECT * FROM history WHERE folio='ES-TEST';
