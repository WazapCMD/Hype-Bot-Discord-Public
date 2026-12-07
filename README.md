# Hype-Bot-Discord

Bot Discord qui suit le cours de **Hyperliquid (HYPE)** en euros et publie toutes les 5 minutes dans un salon :

- 📊 prix actuel et variation sur 24 h (API CoinGecko) ;
- ⚠️ alerte si le prix bouge de plus de 3 % depuis le dernier relevé ;
- 📰 dernières actus HYPE / Hyperliquid (flux RSS CoinAcademy) ;
- petit serveur web intégré (Flask) pour rester actif sur un hébergeur comme Render.

> Les « conseils » affichés sont de simples règles automatiques, pas un conseil en investissement.

## Installation

```bash
git clone https://github.com/WazapCMD/Hype-Bot-Discord-Public.git
cd Hype-Bot-Discord-Public
pip install -r requirements.txt
```

Copiez `.env.example` en `.env` et remplissez :

| Variable | Où la trouver |
|---|---|
| `DISCORD_TOKEN` | [Portail développeur Discord](https://discord.com/developers/applications) → votre application → Bot → Reset Token |
| `CHANNEL_ID` | Discord (mode développeur activé) → clic droit sur le salon → Copier l'identifiant |
| `PORT` (optionnel) | port du serveur web, 8080 par défaut (Render le fournit tout seul) |

Activez l'intent **Message Content** dans l'onglet Bot du portail développeur.

```bash
python bot.py
```

## Héberger sur Render

Créez un *Web Service* depuis ce dépôt, commande de démarrage `python bot.py`, et ajoutez `DISCORD_TOKEN` et `CHANNEL_ID` dans **Environment**.

> ⚠️ Ne publiez jamais votre `.env` ni votre token.
