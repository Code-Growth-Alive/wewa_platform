import logging
import requests
from typing import Dict, Tuple, Optional
from decimal import Decimal
from django.utils import timezone
from django.conf import settings

from flexpay import API as _FlexPayAPIClient

logger = logging.getLogger(__name__)


class FlexPayException(Exception):
    """Exception for FlexPay API errors"""
    pass


class _PatchedFlexPayClient(_FlexPayAPIClient):
    """Subclass of pyflexpay API that uses HTTPS and suppresses print()."""

    def _get_url(self, endpoint):
        if not endpoint.startswith("/"):
            endpoint = f"/{endpoint}"
        return f"https://{self.ip}:{self.port}/api/rest/v1{endpoint}"


class FlexPayGateway:
    """
    FlexPay Payment Gateway
    Uses the pyflexpay SDK to communicate with FlexPay API.
    Supports Payment Service, Check Transaction, and Merchant Payout Service.
    """

    REQUEST_TIMEOUT = 30

    def __init__(self):
        self.auth_token = getattr(settings, 'FLEXPAY_API_TOKEN', None)
        self.merchant_code = getattr(settings, 'FLEXPAY_MERCHANT_ID', None)
        self.merchant_key = getattr(settings, 'FLEXPAY_MERCHANT_KEY', None)
        self.remote_host = getattr(settings, 'FLEXPAY_REMOTE_HOST', 'backend.flexpay.cd')
        self.remote_port = getattr(settings, 'FLEXPAY_REMOTE_PORT', 443)
        self.use_ssl = True
        self.environment = getattr(settings, 'FLEXPAY_ENVIRONMENT', 'sandbox')
        self.sandbox_auto_success = getattr(settings, 'FLEXPAY_SANDBOX_AUTO_SUCCESS', True)
        self.site_url = getattr(settings, 'SITE_URL', '')
        self.callback_url = getattr(settings, 'FLEXPAY_CALLBACK_URL', '')

        if not self.auth_token:
            logger.warning("FlexPay API token not configured in settings")

        self.client = _PatchedFlexPayClient(
            remote_ip=self.remote_host,
            remote_port=self.remote_port,
            authorization_token=self.auth_token,
        )

    def _build_url(self, endpoint: str) -> str:
        if not endpoint.startswith("/"):
            endpoint = f"/{endpoint}"
        return f"https://{self.remote_host}:{self.remote_port}/api/rest/v1{endpoint}"

    def _get_callback_url(self) -> str:
        if self.callback_url:
            return self.callback_url
        return f"{self.site_url}/api/payments/flexpay/webhook/"

    def initiate_mobile_money_payment(
        self,
        amount: Decimal,
        phone_number: str,
        transaction_id: str,
        operator: str = None,
        description: str = "WEWA Platform Payment"
    ) -> Tuple[bool, str, Optional[Dict]]:
        try:
            phone_number = self._normalize_phone(phone_number)

            if self.environment == 'sandbox' and self.sandbox_auto_success:
                order_id = f"SANDBOX-{transaction_id}"
                return True, order_id, {
                    "status": "success",
                    "order_id": order_id,
                    "reference": transaction_id,
                    "amount": float(amount),
                    "phone": phone_number,
                    "operator": operator,
                    "currency": "CDF",
                    "sandbox": True,
                    "timestamp": timezone.now().isoformat()
                }

            logger.info(f"Initiating Mobile Money payment: {transaction_id} for {phone_number}")

            response_data = self.client.payment_service(
                merchant_code=self.merchant_code,
                your_reference=transaction_id,
                customer_phonenumber=phone_number,
                amount=float(amount),
                callbackUrl=self._get_callback_url(),
                transaction_type=1,
                currency="CDF",
            )

            code = response_data.get('code')
            order_number = response_data.get('orderNumber')

            if code == 0 or code == '0':
                logger.info(f"Mobile Money payment initiated successfully: {order_number}")
                return True, order_number, response_data
            else:
                error_msg = response_data.get('message') or "Payment initiation failed"
                logger.error(f"Mobile Money payment failed: {error_msg}")
                return False, None, response_data

        except Exception as e:
            logger.error(f"FlexPay Mobile Money API error: {str(e)}")
            return False, None, None

    def verify_transaction(self, order_number: str) -> Tuple[bool, str, Optional[Dict]]:
        try:
            logger.info(f"Verifying transaction: {order_number}")

            response_data = self.client.check_transaction(orderNumber=order_number)

            transaction = response_data.get('Transaction', {})
            code = response_data.get('code')
            status_code = transaction.get('status')

            if code == 0 or code == '0':
                status_map = {
                    '0': 'completed',
                    0: 'completed',
                    '1': 'failed',
                    1: 'failed',
                }
                normalized_status = status_map.get(status_code, 'pending')
            else:
                normalized_status = 'unknown'

            logger.info(f"Transaction {order_number} status: {normalized_status}")
            return True, normalized_status, response_data

        except Exception as e:
            logger.error(f"FlexPay verification API error: {str(e)}")
            return False, 'unknown', None

    def initiate_payout(
        self,
        amount: Decimal,
        phone_number: str,
        transaction_id: str,
        description: str = "WEWA Platform Payout"
    ) -> Tuple[bool, str, Optional[Dict]]:
        try:
            phone_number = self._normalize_phone(phone_number)

            logger.info(f"Initiating payout: {transaction_id} for {phone_number}")

            response_data = self.client.payout_service(
                merchant_code=self.merchant_code,
                your_reference=transaction_id,
                customer_phonenumber=phone_number,
                amount=float(amount),
                callbackUrl=self._get_callback_url(),
                transaction_type=1,
                currency="CDF",
            )

            code = response_data.get('code')
            order_number = response_data.get('orderNumber')

            if code == 0 or code == '0':
                logger.info(f"Payout initiated successfully: {order_number}")
                return True, order_number, response_data
            else:
                error_msg = response_data.get('message') or "Payout initiation failed"
                logger.error(f"Payout failed: {error_msg}")
                return False, None, response_data

        except Exception as e:
            logger.error(f"FlexPay payout API error: {str(e)}")
            return False, None, None

    def refund_transaction(
        self,
        order_number: str,
        amount: Optional[Decimal] = None,
        reason: str = None
    ) -> Tuple[bool, str, Optional[Dict]]:
        try:
            payload = {
                "order_number": order_number,
                "amount": float(amount) if amount else None,
                "reason": reason or "Customer requested refund"
            }

            logger.info(f"Requesting refund for transaction: {order_number}")

            url = f"{self._build_url('/check')}/{order_number}/refund"
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.auth_token}",
                "Accept": "application/json"
            }

            response = requests.post(
                url,
                json=payload,
                headers=headers,
                timeout=self.REQUEST_TIMEOUT,
            )
            response.raise_for_status()
            data = response.json()

            refund_id = data.get('refund_id') or data.get('refundId') or data.get('orderNumber')

            if response.status_code in [200, 201] and data.get('status') == 'success':
                logger.info(f"Refund initiated successfully: {refund_id}")
                return True, refund_id, data
            else:
                error_msg = data.get('message') or "Refund failed"
                logger.error(f"Refund failed: {error_msg}")
                return False, None, data

        except requests.exceptions.RequestException as e:
            logger.error(f"FlexPay refund API error: {str(e)}")
            return False, None, None
        except Exception as e:
            logger.error(f"Unexpected error processing refund: {str(e)}")
            return False, None, None

    @staticmethod
    def _normalize_phone(phone: str) -> str:
        phone = phone.replace(' ', '').replace('-', '').replace('+', '')
        if phone.startswith('0'):
            phone = '243' + phone[1:]
        if not phone.startswith('243'):
            phone = '243' + phone
        return phone

    def get_merchant_info(self) -> Dict:
        return {
            'merchant': self.merchant_code,
            'auth_token_configured': bool(self.auth_token),
            'environment': self.environment,
            'endpoints': {
                'payment_service': self._build_url('/paymentService'),
                'check_transaction': self._build_url('/check'),
                'payout_service': self._build_url('/merchantPayOutService'),
            }
        }


_flexpay_instance = None


def get_flexpay_gateway() -> FlexPayGateway:
    global _flexpay_instance
    if _flexpay_instance is None:
        _flexpay_instance = FlexPayGateway()
    return _flexpay_instance
