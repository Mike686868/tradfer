# Railway Deployment Instructies

## Stap 1: Railway Account
1. Ga naar https://railway.app
2. Sign up (gratis met $5/maand credit)
3. Link je GitHub account (of deploy direct)

## Stap 2: Nieuw Project
1. Klik "New Project"
2. Kies "Deploy from GitHub repo" OF "Empty Project"
3. Als Empty Project: upload deze code

## Stap 3: Environment Variables Instellen
Ga naar Settings → Variables en voeg toe:

```
TWELVE_DATA_API_KEY=59c79a713ae94f4ea2b177a48740ebf4
AI_INTEGRATIONS_OPENAI_BASE_URL=https://openai-proxy.replit.com/v1
AI_INTEGRATIONS_OPENAI_API_KEY=<your-replit-ai-key>
DATABASE_URL=<railway-postgres-url>
NODE_ENV=production
PORT=5000
```

## Stap 4: PostgreSQL Database (Optioneel)
1. Klik "New" → "Database" → "PostgreSQL"
2. Railway geeft automatisch DATABASE_URL
3. Geen actie nodig - auto-configured

## Stap 5: Deploy
1. Railway detecteert automatisch Node.js
2. Start command: `npm run dev & ./scripts/inngest.sh`
3. Deploy gebeurt automatisch

## Stap 6: Check Logs
- Klik op je deployment
- Bekijk logs voor "Trading cycle" berichten
- Check of bot elke minuut draait

## Kosten
- $5/maand gratis credit (genoeg voor deze bot)
- Bot gebruikt ~$2-3/maand
- Database gratis in Hobby plan

## Troubleshooting

### Bot draait niet
Check logs: `railway logs`

### Database connectie mislukt
Railway PostgreSQL wordt automatisch gelinkt via DATABASE_URL

### Inngest server start niet
Check of scripts/inngest.sh executable is:
```bash
chmod +x scripts/inngest.sh
```

## Verschil met Replit
- ✅ GRATIS 24/7 (binnen $5 credit)
- ✅ Automatisch herstarten bij crash
- ✅ Geen browser open nodig
- ❌ Geen visuele playground (Replit feature)
- ❌ Logs alleen via CLI/dashboard

## Success Check
Na 2 minuten zie je in logs:
```
INFO [Trading Workflow] Starting trading cycle
INFO [checkTradingWindowTool] Checking trading windows
```

Bot draait! ✅
