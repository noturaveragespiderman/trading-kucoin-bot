# coin-announcement-bot

A cryptocurrency trading bot that scans **KuCoin's** announcement page for new coin listings, then
places a buy order for that coin on **Gate.io**. It comes with stop loss, take profit, a trailing
stop loss, Telegram notifications and a test mode.

The idea is to try to take advantage of the price spike a new coin often sees when it is announced
for listing on a major exchange, buying it on Gate.io where many of these coins already trade.

> ⚠️ **Disclaimer / use at your own risk.** This is experimental software for educational purposes.
> Trading crypto is high risk and you can lose money. The "buy on listing announcement" strategy is
> heavily front-run by faster actors and may have no edge net of fees and slippage — paper-trade with
> `TEST: True` and verify expectancy before ever running it live. Nothing here is financial advice.

## Configuration

1. Copy the example config and auth files and fill in your own values:

   ```
   cp config.example.yml config.yml
   cp auth/auth.example.yml auth/auth.yml
   ```

2. Put your **Gate.io API v4** key/secret in `auth/auth.yml` (and, optionally, your Telegram bot
   token + chat ID for notifications). Never commit `auth/auth.yml`.

3. Adjust trade options in `config.yml` (amount per trade, take profit, stop loss, trailing values,
   pairing, and `TEST` mode).

## How to run it

### 1. Create a venv (recommended: python>=3.8, check with `python --version`)

    python3 -m venv env

### 2. Activate the venv

    Linux/macOS:
    source env/bin/activate

    Windows:
    env\Scripts\activate.bat

### 3. Install requirements

    python -m pip install -r requirements.txt

You can now run the bot with `python main.py`.

## Development

See [development_setup.md](development_setup.md) for dev requirements, pre-commit hooks, and how to
run the test/lint tooling.

### Tests

    python -m pytest

### Lint / format

    flake8 src
    black src
