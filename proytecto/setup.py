from pathlib import Path
import secrets
p=Path(__file__).resolve().parent
with (p/'.env').open('x') as f:
    for line in (p/'.env.example').read_text().splitlines():
        f.write(line+secrets.token_hex(20)+'\n')
(p/'.env').chmod(0o600)
print('Claves locales generadas. Usa DEMO_PASSWORD de .env para las cuentas ficticias.')
