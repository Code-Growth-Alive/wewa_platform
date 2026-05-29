# OTP Authentication

Mobile login uses password verification followed by a one-time password.

## Environment

```env
TWILIO_ACCOUNT_SID=
TWILIO_AUTH_TOKEN=
TWILIO_PHONE_NUMBER=
BYPASS_OTP=False
```

`BYPASS_OTP` is disabled by default. Use `BYPASS_OTP=True` only in local development or temporary sandbox testing when SMS delivery is unavailable. Do not enable it in production.

## Flow

1. `POST /api/mobile/auth/login`
   - Validates phone/username and password.
   - Sends an OTP by SMS when Twilio is configured.
   - Returns JWT tokens directly only when `BYPASS_OTP=True`.

2. `POST /api/mobile/auth/verify-otp`
   - Validates a non-expired OTP.
   - OTP codes expire after 10 minutes and are deleted after successful use.

When `DEBUG=True`, the generated OTP is included in the login response to simplify local testing.
