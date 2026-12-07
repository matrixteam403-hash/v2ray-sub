# Contributing to Matrix Sub

Thanks for helping improve the directory. Please keep the original source attribution and the existing Apache-2.0 license.

## Suggest a public subscription

1. Open an issue using the subscription template, including the public URL and its original source repository.
2. State the intended client or format if known. Never submit private URLs, account tokens, passwords or individual credentials.
3. Maintainers can add one URL per line inside the appropriate README code block, credit the source under **Sources and Credits**, and run the checks below.
4. A link returning content is not proof that individual proxies work or are safe.

## Report a problem

Use the bug template, include the browser, device, steps and expected behaviour, and remove any private subscription URL or sensitive data from screenshots or logs.

## Local development

```sh
python3 -m http.server 8000
# Open http://localhost:8000/sub-checker/
python3 -m unittest discover -s tests -v
COUNTS_ONLY=1 DRY_RUN=1 python3 scripts/clean_readme.py
```

The link health check makes network requests; for a read-only report use `DRY_RUN=1 python3 scripts/clean_readme.py`. Do not remove links based on a single network failure; access can vary across networks. The GitHub workflow uses repeated checks and a removal cap.

## راهنمای مشارکت

برای پیشنهاد لینک، آدرس عمومی و منبع اصلی آن را در Issue بفرستید. برای گزارش مشکل، مراحل بازتولید و نوع دستگاه و مرورگر را توضیح دهید؛ هیچ توکن یا لینک خصوصی ارسال نکنید. پیش از Pull Request تست‌های بالا را اجرا کنید.
