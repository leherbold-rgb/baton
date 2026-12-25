"""Adversarial redaction corpus: secrets that must never leave the machine, and ordinary text that must survive.

Every secret below is fake but shaped exactly like the real thing. Run: python3 tests/test_redaction.py
"""
import importlib.machinery
import importlib.util
import json
import re
import sys
import time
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
    'os.environ["API_KEY"] = "PW"', "config['password'] = 'PW'", 'gh auth login --token "PW"',
    "first\nmysql -u root -pPW prod", "first\nsshpass -p PW ssh deploy@prod", "first\n\tsshpass -p 'PW' ssh deploy@prod",
    "first\r\ndocker login -u bot -p PW registry", 'first\nDB_PASSWORD="PW"', "first\nDB_PASSWORD=PW",)] + ["Authorization:\nBearer " + PASSWORD + "0123456789abcdef"]
# Values that hold what usually ends one.
WHOLE = ["hunter22,production", 'abc\\"def12345', "hunter22;x)y", "hunter22 production", "a'b'c12345", "ends-in-1\\\\",
         "string1234567890", "true12345678"]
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
    'secret_fields = "password,api_key,token"', 'url = "https://x.dev/?password=" + pw1 + "&user=" + user1',
    "q = \"password='\" + escape(password1) + \"'\"", 'PASSWORD_HINT = "Use 8 characters or more, 1 of them a number"',
    'PASSWORD_PATTERN = r"^(?=.*\\d).{8,}$"', 'const passwordPattern = "^(?=.*\\d).{8,}$";', 'PASSWORD=""\nNEXT_PUBLIC_SITE_1="app"', 'password = "\nnext_line_2 = "x"',
    'os.environ["API_KEY"] = api_key_from_vault_2', 'if config["password"] == "": pass', 'run --token "$TOKEN"',
    'config["password"] = os.environ["DB_PASSWORD_2"]', "use --token to pass a token\nBearer tokens are fine",
    'mysql is down\nmkdir -p build/output2', 'password: "string(255)"', '{"token_type": "bearer", "max_tokens": "12345678"}',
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
                    self.assertEqual(unnest(out, depth), re.sub(PASSWORD + r"\w*", baton.REDACTED, text))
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
                ("first\nmysql -u root \\\n  -phunter22xyz db", "first\nmysql -u root \\\n  -p%s db" % baton.REDACTED),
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

    def test_the_whole_quoted_value_goes(self):
        for value in WHOLE:
            for start, end in (('DB_PASSWORD="', '" ./run'), ('{"password": "', '", "user": "bot"}'),
                               ('login --password "', '" prod'), ('curl -u "deploy:', '" https://api.example.com')):
                for depth in range(4):
                    with self.subTest(text=start + value + end, depth=depth):
                        out, _ = baton.redact(nest(start + value + end, depth), CFG, jsonl=depth > 0)
                        self.assertEqual(unnest(out, depth), start + baton.REDACTED + end)
        for text in ("DB_PASSWORD='hunter22,production' ./run", "DB_PASSWORD='abc\\'def12345' ./run"):
            for depth in range(3):
                with self.subTest(text=text, depth=depth):
                    out, _ = baton.redact(nest(text, depth), CFG, jsonl=depth > 0)
                    self.assertEqual(unnest(out, depth), "DB_PASSWORD='%s' ./run" % baton.REDACTED)

    def test_a_row_that_was_valid_json_stays_valid(self):
        nested = json.loads("[" * 10 + "false" + "]" * 10)
        for row in ({"password": nested}, {"password": [[[["a", 1]]]]}, ["PASSWORD=", 1234567890, "x"],
                    {"secrets": [[{"a": [[[[[[[[[1]]]]]]]]]}]]}):
            for seps in ((",", ":"), (", ", ": ")):
                with self.subTest(row=row, seps=seps):
                    raw = json.dumps(row, separators=seps)
                    self.assertEqual(json.loads(baton.redact(raw, CFG, jsonl=True)[0]), row)
        # your own pattern can match anything: the row is still readable and the match is still gone
        cfg = dict(CFG, redact_patterns=[r'ACME-\d+"', r'"door": "\w+"'])
        raw = ('{"a": "ACME-4711", "password": "hunter22xyz", "pin": {"password": 1234567890}, "b": "x", '
               '"door": "blue"}')
        for text in (raw + "\n" + '{"c": 1}\n', json.dumps(json.loads(raw), indent=2)):       # rows, or one whole file
            out = baton.redact(text, cfg, jsonl=True)[0]
            row = json.loads(out if text.startswith("{\n") else out.split("\n")[0])
            self.assertEqual(row["password"], baton.REDACTED)
            self.assertEqual(row["pin"], {"password": baton.REDACTED})
            self.assertEqual((row["b"], row["door"]), ("x", baton.REDACTED))
            self.assertNotIn("4711", out)
        spans = dict(CFG, redact_patterns=[r'\["blue", "green"\]'])       # nothing in the row can be replaced on its own
        out = baton.redact('{"doors": ["blue", "green"]}\n{"c": 1}\n', spans, jsonl=True)[0].split("\n")
        self.assertNotIn("blue", out[0])
        self.assertEqual([bool(json.loads(x)) for x in out[:2]], [True, True])

    def test_settings_named_after_tokens_stay_and_numeric_credentials_go(self):
        row = {"tokenizer": "cl100k_base", "token_limit": "12345678", "max_tokens": 12345678, "tokens_used": 123456789,
               "tokens_in": 123456789}
        text = json.dumps(row)
        for depth in range(3):
            self.assertEqual(json.loads(unnest(baton.redact(nest(text, depth), CFG, jsonl=True)[0], depth)), row)
        for name in ("access_token_id", "tokens_password", "tokens_passwd", "tokens_pwd", "tokens_secret"):
            for depth in range(3):
                out = baton.redact(nest(json.dumps({name: 1234567890}), depth), CFG, jsonl=True)[0]
                self.assertEqual(json.loads(unnest(out, depth)), {name: baton.REDACTED})
        self.assertNotIn("12345678", baton.redact("https://tokens:12345678@example.com/x", CFG)[0])

    def test_long_runs_of_backslashes_take_no_time(self):
        run = "\\" * 100000
        for text in ("-----BEGIN PRIV" + "ATE KEY-----" + run + "x", 'DB_PASSWORD="' + run + "x", '"password"=' + run + '"' + PASSWORD,
                     "password" + run + "x", 'password="' + "\\\\'" * 30000, "mysql -p" + run + "x"):
            for jsonl in (False, True):
                with self.subTest(text=text[:40], jsonl=jsonl):
                    start = time.time()
                    baton.redact(text, CFG, jsonl=jsonl)
                    self.assertLess(time.time() - start, 2)

    def test_a_long_row_of_the_same_word_takes_no_time(self):
        for text in ("\nmysql  Ver 8.0" * 10000, "mysql " * 3000, "\nmysqldump -u x" * 10000, "\ndocker login" * 10000,
                     "docker login " * 1500, "\nsshpass -p" * 10000, "SECRET" * 2000, "SECRET_" * 2000 + "=",
                     "\nBearer " * 20000, "\nDB_PASSWORD=" * 10000, 'DB_PASSWORD="' * 10000, "\n" * 100000):
            with self.subTest(text=text[:16]):
                start = time.time()
                baton.redact(json.dumps({"c": text}), CFG, jsonl=True)
                self.assertLess(time.time() - start, 3)

    def test_long_commands_and_names(self):
        for text in ("mysql " + "--opt=x " * 100 + "-pPW db", "docker login " + "--opt=x " * 100 + "-p PW registry",
                     "run mysql " + "--opt=x " * 100 + "-p'PW' db", "x" * 300 + "_PASSWORD=PW",
                     "PASSWORD_" + "x" * 300 + "=PW", "x" * 300 + '_PASSWORD="PW"'):
            for depth in range(3):
                with self.subTest(text=text[:20], depth=depth):
                    out = baton.redact(nest(text.replace("PW", PASSWORD), depth), CFG, jsonl=depth > 0)[0]
                    self.assertEqual(unnest(out, depth), text.replace("PW", baton.REDACTED))

    def test_counts_by_kind(self):
        stats = {}
        baton.redact("gh" + "p_R8kL2mN9qX4vB7cZ1wE5tY3uI6oP0aS2dF4g and AK" + "IAIOSFODNN7EXAMPLE", CFG, stats=stats)
        self.assertEqual(sum(stats.values()), 2)


if __name__ == "__main__":
    sys.argv = [sys.argv[0], "-v"] + sys.argv[1:]
    unittest.main()
