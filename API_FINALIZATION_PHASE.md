# WEWA Finalization API Notes

New endpoints preserve the existing `/api/mobile/` and `/api/` structure where possible.

## Sprint 1

- `GET /owners/search?phone=`: exact owner phone lookup for driver affiliation.
- `POST /affiliations`: driver sends affiliation request.
- `PATCH /affiliations/{id}/respond`: owner accepts/refuses.
- `PATCH /affiliations/{id}/assign-moto`: owner assigns/removes a moto.
- `DELETE /affiliations/{id}`: owner or driver ends affiliation.
- `PATCH /drivers/{id}/profile`: optional driver plate/license/card fields.
- `DELETE /courses/{id}`: customer cancels a pending course.

## Sprint 2

- `POST /payments/create`: creates cash or Mobile Money payment.
- `PATCH /payments/{id}/confirm-cash`: driver confirms cash receipt.
- `POST /deliveries/create`: creates package delivery.
- `POST /deliveries/{id}/accept`: driver accepts delivery.
- `POST /deliveries/{id}/confirm-pickup`: customer confirms pickup.
- `POST /deliveries/{id}/signal-deposit`: driver signals deposit.
- `POST /deliveries/{id}/confirm-deposit`: customer confirms deposit and receives payment id.
- `GET /deliveries/{id}/tracking`: delivery status and driver position.
- `GET /finance/revenues?period=daily|monthly`: role-filtered revenue.

## Sprint 3

- `GET /drivers/nearby?latitude=&longitude=&radius=`: nearby available drivers, radius in meters, default `500`.
- `POST /cotations`: customer rates a driver after completed payment.
- `POST /archives/generate`: admin generates CSV/PDF archives.
- `GET /archives/{rides|payments|sos}.{csv|pdf}`: admin downloads latest archive.

## OTP Bypass

`BYPASS_OTP=False` by default. Set `BYPASS_OTP=True` only in local/sandbox environments when SMS is unavailable. Production must keep the bypass disabled.

Password reset now returns a signed `reset_token` valid for 15 minutes. The token is single-use and invalidated after password update.

## Flexpaie Sandbox

`FLEXPAY_ENVIRONMENT=sandbox` and `FLEXPAY_SANDBOX_AUTO_SUCCESS=True` make Mobile Money payments complete locally without real funds. Set production credentials and disable sandbox auto-success before going live.

## Archives

Celery Beat runs `notifications.tasks.archive_important_data` every 48 hours. Archives are written to `media/archives/`.
