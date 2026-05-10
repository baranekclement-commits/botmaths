# 🤖 Bot Telegram QCM Maths — Bac Première

Un bot Telegram qui t'envoie 6 QCM de maths chaque matin,
générés par Claude (IA Anthropic). Tu réponds avec des boutons,
il te corrige avec des explications claires.

---

## ⚙️ Installation (20 minutes, gratuit)

### Étape 1 — Créer ton bot Telegram

1. Ouvre Telegram et cherche **@BotFather**
2. Tape `/newbot`
3. Donne un nom à ton bot (ex: `Mon QCM Maths`)
4. Donne un username (ex: `monqcmmaths_bot`)
5. BotFather te donne un **token** → copie-le, tu en auras besoin

---

### Étape 2 — Récupérer ta clé API Anthropic

1. Va sur **https://console.anthropic.com**
2. Crée un compte (gratuit)
3. Va dans "API Keys" → "Create Key"
4. Copie la clé (commence par `sk-ant-...`)

---

### Étape 3 — Trouver ton Chat ID Telegram

1. Cherche **@userinfobot** sur Telegram
2. Tape `/start`
3. Il te répond avec ton **Id** → note ce numéro

---

### Étape 4 — Déployer sur Railway (gratuit)

1. Va sur **https://railway.app** et connecte-toi avec GitHub
2. Clique sur **"New Project" → "Deploy from GitHub repo"**
3. Upload les fichiers `bot.py` et `requirements.txt` dans un repo GitHub
4. Dans Railway, va dans **"Variables"** et ajoute :

| Variable | Valeur |
|---|---|
| `TELEGRAM_TOKEN` | ton token BotFather |
| `ANTHROPIC_API_KEY` | ta clé Anthropic |
| `CHAT_ID` | ton ID Telegram (étape 3) |
| `HEURE_ENVOI` | `8` (ou l'heure que tu veux) |

5. Dans **"Settings" → "Start Command"** : `python bot.py`
6. Clique **Deploy** → ton bot tourne 24h/24 !

---

## 🚀 Utilisation

| Commande | Action |
|---|---|
| `/start` | Message de bienvenue |
| `/quiz` | Lance un quiz maintenant |
| Boutons A/B/C/D | Répond à la question |

Le bot t'envoie aussi un quiz **automatiquement chaque matin** à l'heure configurée.

---

## 📁 Fichiers

```
qcm-bot/
├── bot.py           → code principal du bot
├── requirements.txt → dépendances Python
└── README.md        → ce fichier
```
