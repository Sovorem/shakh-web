"""User-facing strings (Armenian) — generated from the course's frozen values; edit STORY.md §10, not this file."""

APP_NAME = 'Շախ'
TAGLINE = 'Արագ քայլեր, անխափան cloud'

BADGE_DB_OK = 'DB միացած է'
BADGE_DB_BAD = 'DB անջատված է'
BADGE_EGRESS_OK = 'Internet egress OK'
BADGE_EGRESS_BAD = 'Internet egress failed'
BADGE_EGRESS_UNKNOWN = 'Internet egress unknown'

EMPTY_NO_DB_TITLE = 'DB-ն միացած չէ'
EMPTY_NO_DB_HINT = 'Ստուգիր DATABASE_URL-ը SSM-ում կամ .env-ում'
EMPTY_NO_ROWS_TITLE = 'Դեռ իրադարձություններ չկան'
EMPTY_NO_ROWS_HINT = 'Սպասիր հաջորդ ինտերվալին ու refresh արա էջը'

LOG_DB_OK = 'DB init ok: iradardzutyunner աղյուսակը պատրաստ է'
LOG_SSM_OK = 'DATABASE_URL ու CHIEF_ARBITER բեռնվել են SSM-ից (us-east-1)'
LOG_SSM_FALLBACK = 'SSM config-ը հասանելի չէ, օգտագործվում է .env'

EVENTS = [
    "Փայլուն ձիու քայլ",
    "Թագուհու անսպասելի զոհաբերություն",
    "Մատ 2 քայլից",
    "Ժամանակը սպառվեց",
    "Նավակի արագ գրոհ",
    "Փղի հաղթական քայլ",
    "Զինվորի առաջխաղացում",
    "Փայլուն փոխատեղում",
    "Ոչ-ոքի առաջարկ",
    "Ռազմավարական նահանջ"
]

WHO = [
    "Արագաշարժ Սուրոյի կողմից",
    "2-րդ սեղանի նորեկի կողմից",
    "Սուրճը թափած խաղացողի կողմից",
    "Գիշերային վարպետի կողմից",
    "Լռակյաց վարպետի կողմից",
    "Բլիցի սիրահարի կողմից",
    "Անվախ զինվորի կողմից",
    "Տակտիկոս Արոյի կողմից",
    "5-րդ սեղանի աստղի կողմից",
    "Ակնոցավոր վարպետի կողմից",
    "Փորձառու մրցակցի կողմից",
    "Անակնկալ հյուրի կողմից",
    "Ժամացույցի վարպետի կողմից",
    "Ճշգրիտ հարվածողի կողմից",
    "Արագ շախմատիստի կողմից",
    "Վերջին րոպեի մասնակցի կողմից",
    "Սկսնակ քայլողի կողմից",
    "Թեժ մարտիկի կողմից"
]


def header_line(arbiter: str) -> str:
    return 'Շախի գլխավոր մրցավար՝ {arbiter}'.format(arbiter=arbiter)


def log_listening(host: str, port: int) -> str:
    return 'Shakh-ը լսում է http://{host}:{port} հասցեում'.format(host=host, port=port)
