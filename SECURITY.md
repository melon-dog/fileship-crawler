# Security policy

## Reporting a vulnerability

Please use GitHub's private vulnerability reporting: open the **Security** tab
of this repository and click **Report a vulnerability**. Do not open a public
issue for security-sensitive reports.

## Secrets

`ARCHIVE_ACCESS` and `ARCHIVE_SECRET` are read from `.env`, which is ignored by
Git. Never commit real credentials. If you accidentally commit them, rotate
them immediately at https://archive.org/account/s3.php.
