"""
FlexPaie Payment Gateway Integration
Handles integration with FlexPaie payment service for Mobile Money and Card payments
"""

import requests
import logging
from django.utils import timezone
from typing import Dict, Tuple, Optional
from django.conf import settings
from decimal import Decimal

logger = logging.getLogger(__name__)


class FlexPayException(Exception):
    """Exception for FlexPaie API errors"""
    pass


class FlexPayGateway:
    """
    FlexPaie Payment Gateway
    Manages payment processing through FlexPaie APIs
    """
    
    # API Endpoints
    MOBILE_MONEY_ENDPOINT = "https://backend.flexpay.cd/api/rest/v1/paymentService"
    CARD_PAYMENT_ENDPOINT = "https://beta-cardpayment.flexpay.cd/v1.1/pay"
    TRANSACTION_CHECK_ENDPOINT = "https://beta-apicheck.flexpaie.com/api/rest/v1/check"
    
    # Timeout for API requests (in seconds)
    REQUEST_TIMEOUT = 30
    
    def __init__(self):
        """Initialize FlexPaie gateway with credentials from settings"""
        self.api_token = getattr(settings, 'FLEXPAY_API_TOKEN', None)
        self.merchant_id = getattr(settings, 'FLEXPAY_MERCHANT_ID', None)
        self.merchant_key = getattr(settings, 'FLEXPAY_MERCHANT_KEY', None)
        self.environment = getattr(settings, 'FLEXPAY_ENVIRONMENT', 'sandbox')
        self.sandbox_auto_success = getattr(settings, 'FLEXPAY_SANDBOX_AUTO_SUCCESS', True)
        
        if not self.api_token:
            logger.warning("FlexPaie API token not configured in settings")
    
    def _get_headers(self) -> Dict[str, str]:
        """
        Build authorization headers for API requests
        """
        return {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_token}",
            "Accept": "application/json"
        }
    
    def initiate_mobile_money_payment(
        self,
        amount: Decimal,
        phone_number: str,
        transaction_id: str,
        operator: str = None,
        description: str = "WEWA Platform Payment"
    ) -> Tuple[bool, str, Optional[Dict]]:
        """
        Initiate a Mobile Money payment through FlexPaie
        
        Args:
            amount: Payment amount
            phone_number: Customer phone number (format: 243XXXXXXXXX or 0XXXXXXXXX)
            transaction_id: Unique transaction reference from WEWA system
            operator: Mobile operator (VODACOM, AIRTEL, ORANGE) - auto-detect if None
            description: Payment description
        
        Returns:
            Tuple of (success: bool, order_id: str, response_data: dict or None)
        """
        try:
            # Normalize phone number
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
            
            payload = {
                "amount": float(amount),
                "phone": phone_number,
                "reference": transaction_id,
                "operator": operator,
                "description": description,
                "currency": "CDF"
            }
            
            logger.info(f"Initiating Mobile Money payment: {transaction_id} for {phone_number}")
            
            response = requests.post(
                self.MOBILE_MONEY_ENDPOINT,
                json=payload,
                headers=self._get_headers(),
                timeout=self.REQUEST_TIMEOUT
            )
            
            response.raise_for_status()
            data = response.json()
            
            # Extract order ID from response
            order_id = data.get('order_id') or data.get('orderId') or data.get('reference')
            
            if response.status_code in [200, 201] and data.get('status') in ['success', 'pending']:
                logger.info(f"Mobile Money payment initiated successfully: {order_id}")
                return True, order_id, data
            else:
                error_msg = data.get('message') or "Payment initiation failed"
                logger.error(f"Mobile Money payment failed: {error_msg}")
                return False, None, data
        
        except requests.exceptions.RequestException as e:
            logger.error(f"FlexPaie Mobile Money API error: {str(e)}")
            return False, None, None
        except Exception as e:
            logger.error(f"Unexpected error in mobile money payment: {str(e)}")
            return False, None, None
    
    def initiate_card_payment(
        self,
        amount: Decimal,
        email: str,
        transaction_id: str,
        full_name: str,
        description: str = "WEWA Platform Payment"
    ) -> Tuple[bool, str, Optional[Dict]]:
        """
        Initiate a Card payment through FlexPaie
        
        Args:
            amount: Payment amount
            email: Customer email
            transaction_id: Unique transaction reference
            full_name: Customer full name
            description: Payment description
        
        Returns:
            Tuple of (success: bool, order_id: str, response_data: dict or None)
        """
        try:
            payload = {
                "amount": float(amount),
                "email": email,
                "reference": transaction_id,
                "name": full_name,
                "description": description,
                "currency": "CDF"
            }
            
            logger.info(f"Initiating Card payment: {transaction_id} for {email}")
            
            response = requests.post(
                self.CARD_PAYMENT_ENDPOINT,
                json=payload,
                headers=self._get_headers(),
                timeout=self.REQUEST_TIMEOUT
            )
            
            response.raise_for_status()
            data = response.json()
            
            # Extract order ID
            order_id = data.get('order_id') or data.get('orderId') or data.get('reference')
            payment_url = data.get('payment_url') or data.get('paymentUrl')
            
            if response.status_code in [200, 201]:
                logger.info(f"Card payment initiated successfully: {order_id}")
                return True, order_id, {**data, 'payment_url': payment_url}
            else:
                error_msg = data.get('message') or "Payment initiation failed"
                logger.error(f"Card payment failed: {error_msg}")
                return False, None, data
        
        except requests.exceptions.RequestException as e:
            logger.error(f"FlexPaie Card Payment API error: {str(e)}")
            return False, None, None
        except Exception as e:
            logger.error(f"Unexpected error in card payment: {str(e)}")
            return False, None, None
    
    def verify_transaction(self, order_number: str) -> Tuple[bool, str, Optional[Dict]]:
        """
        Verify the status of a transaction
        
        Args:
            order_number: Order/transaction number returned from payment initiation
        
        Returns:
            Tuple of (success: bool, status: str, response_data: dict or None)
            Status can be: 'completed', 'failed', 'pending', 'cancelled'
        """
        try:
            url = f"{self.TRANSACTION_CHECK_ENDPOINT}/{order_number}"
            
            logger.info(f"Verifying transaction: {order_number}")
            
            response = requests.get(
                url,
                headers=self._get_headers(),
                timeout=self.REQUEST_TIMEOUT
            )
            
            response.raise_for_status()
            data = response.json()
            
            status = data.get('status', 'unknown').lower()
            
            # Normalize status values
            status_map = {
                'success': 'completed',
                'completed': 'completed',
                'paid': 'completed',
                'failed': 'failed',
                'error': 'failed',
                'pending': 'pending',
                'cancelled': 'cancelled',
            }
            normalized_status = status_map.get(status, status)
            
            logger.info(f"Transaction {order_number} status: {normalized_status}")
            return True, normalized_status, data
        
        except requests.exceptions.RequestException as e:
            logger.error(f"FlexPaie verification API error: {str(e)}")
            return False, 'unknown', None
        except Exception as e:
            logger.error(f"Unexpected error verifying transaction: {str(e)}")
            return False, 'unknown', None
    
    def refund_transaction(
        self,
        order_number: str,
        amount: Optional[Decimal] = None,
        reason: str = None
    ) -> Tuple[bool, str, Optional[Dict]]:
        """
        Refund a completed transaction
        
        Args:
            order_number: Original order/transaction number
            amount: Refund amount (None for full refund)
            reason: Reason for refund
        
        Returns:
            Tuple of (success: bool, refund_id: str, response_data: dict or None)
        """
        try:
            payload = {
                "order_number": order_number,
                "amount": float(amount) if amount else None,
                "reason": reason or "Customer requested refund"
            }
            
            logger.info(f"Requesting refund for transaction: {order_number}")
            
            refund_endpoint = f"{self.TRANSACTION_CHECK_ENDPOINT}/{order_number}/refund"
            
            response = requests.post(
                refund_endpoint,
                json=payload,
                headers=self._get_headers(),
                timeout=self.REQUEST_TIMEOUT
            )
            
            response.raise_for_status()
            data = response.json()
            
            refund_id = data.get('refund_id') or data.get('refundId')
            
            if response.status_code in [200, 201] and data.get('status') == 'success':
                logger.info(f"Refund initiated successfully: {refund_id}")
                return True, refund_id, data
            else:
                error_msg = data.get('message') or "Refund failed"
                logger.error(f"Refund failed: {error_msg}")
                return False, None, data
        
        except requests.exceptions.RequestException as e:
            logger.error(f"FlexPaie refund API error: {str(e)}")
            return False, None, None
        except Exception as e:
            logger.error(f"Unexpected error processing refund: {str(e)}")
            return False, None, None
    
    @staticmethod
    def _normalize_phone(phone: str) -> str:
        """
        Normalize phone number to FlexPaie format (243XXXXXXXXX)
        
        Args:
            phone: Phone number in various formats
        
        Returns:
            Normalized phone number
        """
        # Remove spaces, dashes, and plus signs
        phone = phone.replace(' ', '').replace('-', '').replace('+', '')
        
        # Convert 0XXXXXXXXX to 243XXXXXXXXX
        if phone.startswith('0'):
            phone = '243' + phone[1:]
        
        # Ensure it starts with country code
        if not phone.startswith('243'):
            phone = '243' + phone
        
        return phone
    
    def get_merchant_info(self) -> Dict:
        """Get merchant information and account details"""
        return {
            'merchant_id': self.merchant_id,
            'api_token_configured': bool(self.api_token),
            'endpoints': {
                'mobile_money': self.MOBILE_MONEY_ENDPOINT,
                'card': self.CARD_PAYMENT_ENDPOINT,
                'verification': self.TRANSACTION_CHECK_ENDPOINT,
            }
        }


# Singleton instance
_flexpay_instance = None


def get_flexpay_gateway() -> FlexPayGateway:
    """Get or create FlexPaie gateway instance"""
    global _flexpay_instance
    if _flexpay_instance is None:
        _flexpay_instance = FlexPayGateway()
    return _flexpay_instance
