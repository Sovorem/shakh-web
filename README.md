# shakh-web

Սա Շախի (օնլայն շախմատի ու կիբերսպորտային մրցաշարերի պլատֆորմ) DEMO վեբ app-ն է Sovorem.am-ի «AWS-ի հիմունքներ» դասընթացի համար։ Այն գրված է Python-ով, run է արվում `uv sync` ու `uv run main.py` հրամաններով և լսում է 8080 port-ը։ Կոնֆիգուրացիան (`DATABASE_URL`, `CHIEF_ARBITER`) վերցնում է SSM Parameter Store-ից, իսկ եթե SSM-ը հասանելի չէ՝ `.env` ֆայլից։ Գլխավոր էջում ցույց է տալիս DB-ի ու internet egress-ի status-ը և վերջին live իրադարձությունները, որոնք ինքն ամեն 5 վայրկյանը մեկ գրանցում է Postgres-ում։

## Run

```sh
uv sync
uv run main.py
```

Config (SSM Parameter Store, region `us-east-1`; fallback `.env`, see `.env.example`):

| Key | SSM parameter |
| --- | --- |
| `DATABASE_URL` | `/DATABASE_URL` |
| `CHIEF_ARBITER` | `/CHIEF_ARBITER` |

Endpoints: `GET /` (status + live feed), `GET /healthz`. Port `8080` (`PORT` env).
