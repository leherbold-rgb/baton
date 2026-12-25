"""Adversarial redaction corpus: secrets that must never leave the machine, and ordinary text that must survive.

Every secret below is fake but shaped exactly like the real thing. Run: python3 tests/test_redaction.py
"""
import importlib.machinery
import importlib.util
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
loader = importlib.machinery.SourceFileLoader("baton", str(HERE.parent / "baton_cli.py"))
spec = importlib.util.spec_from_loader("baton", loader)
baton = importlib.util.module_from_spec(spec)
loader.exec_module(baton)

CFG = dict(baton.DEFAULTS)

# (description, text containing a secret, the secret part that must disappear)
# "@@" is removed at load time. It keeps these fakes from looking like real keys to secret scanners
# (GitHub push protection blocks them otherwise); the tests see the full, real-shaped strings.
SECRETS = [
    ("anthropic key", "export ANTHROPIC_API_KEY=sk-@@ant-api03-Zq8xV1mN4bT7yK2pL9wR3sD6fG0hJ5cA-xYz12345", "Zq8xV1mN4bT7yK2pL9wR3sD6fG0hJ5cA"),
    ("openai project key", "key sk-@@proj-AbC1dEf2GhI3jKl4MnO5pQr6StU7vWx8YzA9bCd0", "AbC1dEf2GhI3jKl4MnO5pQr6StU7vWx8"),
    ("github classic token", "gh@@p_R8kL2mN9qX4vB7cZ1wE5tY3uI6oP0aS2dF4g", "R8kL2mN9qX4vB7cZ1wE5tY3uI6oP0aS2dF4g"),
    ("github fine-grained", "github_@@pat_11ABCDEFG0aBcDeFgHiJkL_mNoPqRsTuVwXyZ0123456789aBcDeFgHiJkLmNoPqRsTuVw", "mNoPqRsTuVwXyZ0123456789"),
    ("aws access key id", "AK@@IAIOSFODNN7EXAMPLE", "AK@@IAIOSFODNN7EXAMPLE"),
    ("aws secret in config", "aws_secret_access_key = wJalr@@XUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY", "wJalr@@XUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"),
    ("aws secret bare in env", "AWS_SECRET_ACCESS_KEY=wJalr@@XUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY", "wJalr@@XUtnFEMI/K7MDENG"),
    ("stripe live", "STRIPE_KEY=sk_@@live_51HqLyjWDarjtT1zdp7dcXz9ab", "51HqLyjWDarjtT1zdp7dcXz9ab"),
    ("stripe restricted", "rk_@@live_51HqLyjWDarjtT1zdp7dcXz9ab", "51HqLyjWDarjtT1zdp7dcXz9ab"),
    ("slack bot", "token xo@@xb-123456789012-1234567890123-AbCdEfGhIjKlMnOpQrStUvWx", "AbCdEfGhIjKlMnOpQrStUvWx"),
    ("slack webhook", "https://hooks.sl@@ack.com/services/T00000000/B00000000/XXXXXXXXXXXXXXXXXXXXXXXX", "XXXXXXXXXXXXXXXXXXXXXXXX"),
    ("google api key", "AI@@zaSyD-9tSrke72PouQMnMX-a7eZSW0jkFMBWY", "AI@@zaSyD-9tSrke72PouQMnMX"),
    ("sendgrid", "SG@@.ngeVfQFYQlKU0ufo8x5d1A.TwL2iGABf9DHoTf-09kqeF8tAmbihYzrnopKc-1s5cr", "TwL2iGABf9DHoTf-09kqeF8tAmbihYzrnopKc"),
    ("huggingface", "hf@@_aBcDeFgHiJkLmNoPqRsTuVwXyZaBcDeFgH", "aBcDeFgHiJkLmNoPqRsTuVwXyZaBcDeFgH"),
    ("replicate", "r8@@_aBcDeFgHiJkLmNoPqRsTuVwXyZ0123456789ab", "aBcDeFgHiJkLmNoPqRsTuVwXyZ"),
    ("digitalocean", "dop_@@v1_4f0c9b8a7e6d5c4b3a29180f7e6d5c4b3a29180f7e6d5c4b3a29180f7e6d5c4b", "4f0c9b8a7e6d5c4b3a29180f7e6d5c4b"),
    ("shopify", "sh@@pat_1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d", "1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d"),
    ("telegram bot", "bot token 1234567890:AA@@HdqTcvCH1vGWJxfSeofSAs0K5PALDsaw", "AAHdqTcvCH1vGWJxfSeofSAs0K5PALDsaw"),
    ("discord bot token", "MTIz@@NDU2Nzg5MDEyMzQ1Njc4.GhIjKl.aBcDeFgHiJkLmNoPqRsTuVwXyZ0123456789", "aBcDeFgHiJkLmNoPqRsTuVwXyZ0123456789"),
    ("npm token", "//registry.npmjs.org/:_authToken=np@@m_aBcDeFgHiJkLmNoPqRsTuVwXyZ0123456789", "aBcDeFgHiJkLmNoPqRsTuVwXyZ0123456789"),
    ("gitlab", "gl@@pat-xYz@@123AbC456dEf789gH", "xYz@@123AbC456dEf789gH"),
    ("jwt / supabase", "eyJ@@hbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoic2VydmljZV9yb2xlIn0.Ab3dE5fG7hI9jK1lM3nO5pQ7rS9t", "eyJyb2xlIjoic2VydmljZV9yb2xlIn0"),
    ("postgres url", "DATABASE_URL=postgres://admin:S3cr3tPassw0rd@db.example.com:5432/app", "S3cr3tPassw0rd"),
    ("redis url", "redis://:Pa55wordWithDigits9@cache.internal:6379", "Pa55wordWithDigits9"),
    ("azure storage", "DefaultEndpointsProtocol=https;AccountName=acme;Account@@Key=Eby8@@vdM02xNOcqFlqUwJPLlmEtlCDXJ1OUzFT50uSRZ6IFsuFq2UVErCz4I6tq/K1SZFPTOtr/KBHBeksoGMGw==;EndpointSuffix=core.windows.net", "Eby8@@vdM02xNOcqFlqUwJPLlmEtlCDXJ1"),
    ("gcp service account", '"private_key": "-----BEGIN PRIV@@ATE KEY-----\\nMIIEvQIBADANBgkqhkiG9w0BAQEFAASC\\n-----END PRIV@@ATE KEY-----\\n"', "MIIEvQIBADANBgkqhkiG9w0BAQEFAASC"),
    ("private key truncated", "-----BEGIN OPENSSH PRIV@@ATE KEY-----\nb3BlbnNzaC1rZXktdjEAAAAABG5vbmUAAAAEbm9uZQAAAAAAAAABAAAAMwAAAAtz", "b3BlbnNzaC1rZXktdjEAAAAABG5vbmU"),
    ("mysql cli password", "mysql -u root -pHunter2Secret! -h db prod", "Hunter2Secret"),
    ("curl basic auth", "curl -u deploy:Tr0ub4dor3xyz https://api.example.com", "Tr0ub4dor3xyz"),
    ("password flag", "psql --password=CorrectHorse9Battery prod", "CorrectHorse9Battery"),
    ("sshpass", "sshpass -p 'Sup3rS3cret!' ssh deploy@prod", "Sup3rS3cret"),
    ("docker login", "docker login -u bot -p dckr_@@pat_aBcDeFgHiJkLmNoPqRsTuVwXy registry", "aBcDeFgHiJkLmNoPqRsTuVwXy"),
    ("bearer header", "Authorization: Bearer ya@@29.a0AfH6SMBx8kq9Zr2vNnLmP4tQwErTyUiOpAsDfGh", "a0AfH6SMBx8kq9Zr2vNnLmP4tQwErTyUiOpAsDfGh"),
    ("generic env secret", "CLIENT_SECRET=9f8e7d6c5b4a39281706f5e4d3c2b1a0", "9f8e7d6c5b4a39281706f5e4d3c2b1a0"),
    ("random token in json", '{"session": "Zt8Qm4Lp2Rv9Xk6Wn3Yb7Hc5Jd1Fg0Ts8Uq"}', "Zt8Qm4Lp2Rv9Xk6Wn3Yb7Hc5Jd1Fg0Ts8Uq"),
    ("random token in prose", "the key they gave me is Xq7Lm2Pz9Rt4Vk8Wn3Bc6Hd1Jf5Gs0Ny7Q, use it for the import", "Xq7Lm2Pz9Rt4Vk8Wn3Bc6Hd1Jf5Gs0Ny7Q"),
    ("vercel token", "VERCEL_TOKEN=AbCdEf12GhIjKl34MnOpQr56", "AbCdEf12GhIjKl34MnOpQr56"),
    ("twilio", "S@@K0123456789abcdef0123456789abcdef with auth A@@C0123456789abcdef0123456789abcdef", "S@@K0123456789abcdef0123456789abcdef"),
]
SECRETS = [(n, t.replace("@@", ""), x.replace("@@", "")) for n, t, x in SECRETS]

# Ordinary text that must come through unchanged.
SAFE = [
    "commit 3394bf3aecd50879415f1f8804dd5686af47bff8 on main",
    "session 11111111-2222-3333-4444-555555555555 resumed",
    "edited /Users/leo/code/DayBreak-Project/src/components/ScheduleGrid.tsx",
    "API_KEY = process.env.STRIPE_API_KEY",
    "password: string; // required field",
    "SECRET_NAME=${SECRET_NAME}",
    "run mkdir -p build/output && npm run build",
    "useEffect(() => { setScheduleForCurrentWeekAndTimezone(data) }, [])",
    "sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "the user asked to rotate the token next week, no token pasted here",
    "https://github.com/UseSunBreak/DayBreak-Project/pull/44",
    "ImportError: cannot import name 'ScheduleOptimizerWithConstraints' from 'scheduler'",
    "data:image/png;base64 omitted",
    "TOKEN_LIMIT = 4096",
    '"cwd":"/private/var/folders/ms/kxxhk3895zx7gh2qgmrpjpxc0000gn/T/baton-e2e.lVCz9k/Users/leo/work/sunbreak app"',
    "/Users/leo/Library/Application Support/Claude/scratch-workspaces/90f6cc8e-b225-4228-87b8-3e4895c82203/notes",
    "node_modules/.pnpm/@babel+core@7.24.0_supports-color@8.1.1/node_modules/@babel/core/lib/index.js",
]

# Quoted values. In a conversation file each of these sits inside a JSON string, so its quotes are escaped (\"),
# and once more for every level of JSON quoted inside JSON (\\\").
PASSWORD = "hunter22xyz"
QUOTED = [t.replace("PW", PASSWORD) for t in (
    'DB_PASSWORD="PW"', "DB_PASSWORD='PW'", 'export DB_PASSWORD="PW" && ./run', 'API_KEY: "PW"', "api_key = 'PW'",
    '{"password": "PW", "user": "bot"}', "{'password': 'PW'}", '{"client_secret":"PW"}',
    'login --password "PW" prod', "login --password 'PW' prod", 'login --password="PW"', 'login --pass "PW"',
    'sshpass -p "PW" ssh deploy@prod', 'docker login -u bot -p "PW" registry', 'mysql -u root -p"PW" prod',
    "mysql -u root -p'PW' prod", 'curl -u "deploy:PW" https://api.example.com', 'echo "DB_PASSWORD=PW" >> .env',
    'psql "postgres://admin:PW@db.example.com/app"', 'line one\nDB_PASSWORD="PW"\nline three',
)]
# Code around passwords that holds no password.
SAFE_CODE = [
    'password = input("Password: ")', 'password = input()', "password: str = \"\"", 'def login(user, password: Optional[str] = None):',
    'if password == "": raise ValueError("password is empty")', 'login --password "$PASSWORD" prod',
    'DB_PASSWORD="$PASSWORD"', 'DB_PASSWORD="${DB_PASSWORD}"', 'DB_PASSWORD="$(cat secret.txt)"',
    'password = os.environ["DB_PASSWORD"]', 'api_key = os.getenv("API_KEY")', 'const apiKey = process.env["API_KEY"];',
    'API_KEY="your-api-key-here"', 'API_KEY="<your key>"', '--password "<password>"', 'password: "{{ db_password }}"',
    'print("password: %s" % password)', '{"password": password, "api_key": api_key}', '<input type="password" name="password">',
    'interface Login { "password": string; "token": string }', '{"password": null, "token": ""}', 'PASSWORD="changeme"',
    '{"type": "object", "required": ["password"], "properties": {"password": {"type": "string"}}}',
]


def nest(text, depth):
    """text as it looks inside `depth` levels of JSON."""
    for _ in range(depth):
        text = json.dumps({"c": text})
    return text


def unnest(text, depth):
    for _ in range(depth):
        text = json.loads(text)["c"]
    return text


class Corpus(unittest.TestCase):
    def test_every_secret_is_removed(self):
        missed = []
        for name, text, secret in SECRETS:
            for jsonl in (False, True):
                t = json.dumps({"c": text}) if jsonl else text
                out, _ = baton.redact(t, CFG, jsonl=jsonl)
                if secret in out:
                    missed.append("%s (%s)" % (name, "jsonl" if jsonl else "text"))
        self.assertEqual(missed, [], "secrets that got through: %s" % ", ".join(missed))

    def test_ordinary_text_survives(self):
        changed = [t for t in SAFE if baton.redact(t, CFG)[0] != t]
        self.assertEqual(changed, [], "ordinary text that was changed: %s" % changed)

    def test_quoted_passwords_are_removed_however_deep_the_quotes_are_escaped(self):
        for text in QUOTED:
            for depth in range(4):
                with self.subTest(text=text, depth=depth):
                    out, n = baton.redact(nest(text, depth), CFG, jsonl=depth > 0)
                    # still valid JSON at every level, and only the password changed
                    self.assertEqual(unnest(out, depth), text.replace(PASSWORD, baton.REDACTED))
                    self.assertEqual(n, 1)
                    self.assertEqual(baton.redact(out, CFG, jsonl=depth > 0)[0], out)

    def test_ordinary_code_in_a_conversation_survives(self):
        for text in SAFE + SAFE_CODE:
            for depth in range(4):
                with self.subTest(text=text, depth=depth):
                    self.assertEqual(unnest(baton.redact(nest(text, depth), CFG, jsonl=depth > 0)[0], depth), text)

    def test_a_redacted_row_is_still_valid_json(self):
        token = "Xq7Lm2Pz9Rt4Vk8Wn3Bc6Hd1Jf5Gs0Ny7Q"
        pem = "-----BEGIN RSA PRIV" + "ATE KEY-----"
        for text, want in (
                ("the key:\n" + token, "the key:\n" + baton.REDACTED),
                ("the key:\t" + token, "the key:\t" + baton.REDACTED),
                ("it\u2019" + token, "it\u2019" + baton.REDACTED),
                ('grep "%s" notes.txt' % pem, 'grep "%s" notes.txt' % baton.REDACTED),
                ("C:\\new\\" + token, "C:\\new\\" + baton.REDACTED)):
            for depth in (1, 2, 3):
                with self.subTest(text=text, depth=depth):
                    self.assertEqual(unnest(baton.redact(nest(text, depth), CFG, jsonl=True)[0], depth), want)

    def test_numbers_in_a_conversation_file(self):
        """Token counts are numbers next to a name like total_tokens: replacing one would break the row."""
        for seps in ((",", ":"), (", ", ": ")):
            usage = {"info": {"last": {"output_tokens": 123456, "total_tokens": 12345678}}, "totalTokenCount": 1234567,
                     "token_ids": [[12345678, 12345679]], "a": {"b": {"c": {"d": {"max_tokens": 1234}}}}}
            for row in (usage, {"output": json.dumps(usage, separators=seps)}):
                raw = json.dumps(row, separators=seps)
                self.assertEqual(json.loads(baton.redact(raw, CFG, jsonl=True)[0]), row)
            pin = {"input": {"args": {"password": 1234567890}}}
            for row, want in ((pin, {"input": {"args": {"password": baton.REDACTED}}}),
                              ({"secret_ids": [1234567890]}, {"secret_ids": [baton.REDACTED]})):
                self.assertEqual(json.loads(baton.redact(json.dumps(row, separators=seps), CFG, jsonl=True)[0]), want)
                nested = baton.redact(nest(json.dumps(row, separators=seps), 1), CFG, jsonl=True)[0]
                self.assertEqual(json.loads(unnest(nested, 1)), want)

    def test_counts_by_kind(self):
        stats = {}
        baton.redact("gh" + "p_R8kL2mN9qX4vB7cZ1wE5tY3uI6oP0aS2dF4g and AK" + "IAIOSFODNN7EXAMPLE", CFG, stats=stats)
        self.assertEqual(sum(stats.values()), 2)


if __name__ == "__main__":
    sys.argv = [sys.argv[0], "-v"] + sys.argv[1:]
    unittest.main()
