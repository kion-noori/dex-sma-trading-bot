# Security notes

This public snapshot is paper-only. Please keep it that way in any fork you publish.

- Never commit `.env`, wallet files, private keys, mnemonic phrases, or a Telegram bot token.
- Never put a token or key in the config sheet. The loader drops token-like setting keys if they appear.
- The engine does not load keys and does not sign or send transactions.
- Paper fills use read-only quote endpoints only.
- If you add a live path in a private checkout, keep dedicated bot wallets isolated from personal funds.
