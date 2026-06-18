from typing import Dict, Iterable, Tuple


_TAG_DESCRIPTIONS = {
    'Authentication': 'Web/Admin authentication and account access.',
    'Users': 'User profile and account management.',
    'Rides': 'Ride lifecycle and ride operations.',
    'Deliveries': 'Delivery lifecycle and delivery operations.',
    'Payments': 'Pricing, payments, transactions and earnings.',
    'Motorcycles': 'Motorcycle and fleet management.',
    'Notifications': 'Notifications, messaging, ratings and SOS alerts.',
    'History': 'Audit trail and historical records.',
    'Dashboard': 'Dashboard and analytics endpoints.',
    'System': 'System health and utility endpoints.',
    'Mobile Authentication': 'Authentication endpoints for mobile clients.',
    'Mobile Passenger': 'Passenger endpoints for mobile clients.',
    'Mobile Drivers': 'Driver endpoints for mobile clients.',
    'Mobile Rides': 'Ride operations for mobile clients.',
    'Mobile Payments': 'Create payments, pay via FlexPay mobile money, confirm cash payments, and view payment history.',
    'Mobile Pricing': 'Pricing endpoints for mobile clients.',
    'Mobile Finance': 'Finance and earnings endpoints for mobile clients.',
    'Mobile Tracking': 'Location tracking endpoints for mobile clients.',
    'Mobile Admin': 'Administration endpoints for mobile clients.',
}

_TAG_SYNONYMS = {
    'auth': 'Authentication',
    'authentication': 'Authentication',
    'user management': 'Users',
    'users': 'Users',
    'rides': 'Rides',
    'deliveries': 'Deliveries',
    'payment': 'Payments',
    'payments': 'Payments',
    'pricing & estimates': 'Payments',
    'pricing': 'Payments',
    'motorcycles': 'Motorcycles',
    'fleet': 'Motorcycles',
    'maintenance': 'Motorcycles',
    'notifications': 'Notifications',
    'notifications - messaging': 'Notifications',
    'notifications - sos & alerts': 'Notifications',
    'messages': 'Notifications',
    'ratings': 'Notifications',
    'sos': 'Notifications',
    'history': 'History',
    'dashboard': 'Dashboard',
    'analytics': 'Dashboard',
    'admin management': 'Dashboard',
    'system': 'System',
    'mobile auth': 'Mobile Authentication',
    'mobile passenger': 'Mobile Passenger',
    'mobile - passenger': 'Mobile Passenger',
    'mobile - passenger (customer)': 'Mobile Passenger',
    'mobile - drivers': 'Mobile Drivers',
    'mobile drivers': 'Mobile Drivers',
    'mobile rides': 'Mobile Rides',
    'mobile payment': 'Mobile Payments',
    'mobile payments': 'Mobile Payments',
    'mobile pricing': 'Mobile Pricing',
    'mobile finance': 'Mobile Finance',
    'mobile tracking': 'Mobile Tracking',
    'mobile - admin': 'Mobile Admin',
    'mobile admin': 'Mobile Admin',
}


def _guess_tag_from_path(path: str) -> str:
    if path.startswith('/api/mobile/'):
        if '/auth/' in path:
            return 'Mobile Authentication'
        if '/passengers/' in path:
            return 'Mobile Passenger'
        if '/drivers/' in path:
            return 'Mobile Drivers'
        if '/rides/' in path:
            return 'Mobile Rides'
        if '/payments/' in path:
            return 'Mobile Payments'
        if '/pricing/' in path:
            return 'Mobile Pricing'
        if '/finance/' in path:
            return 'Mobile Finance'
        if '/location/' in path:
            return 'Mobile Tracking'
        if '/admin/' in path:
            return 'Mobile Admin'
        return 'Mobile Rides'

    if '/auth/' in path:
        return 'Authentication'
    if '/users/' in path or '/profile/' in path or '/owner/' in path or '/driver/' in path:
        return 'Users'
    if '/rides/' in path:
        return 'Rides'
    if '/deliveries/' in path:
        return 'Deliveries'
    if '/payments/' in path or '/pricing' in path or '/revenues/' in path:
        return 'Payments'
    if '/motorcycles/' in path or '/fleet/' in path or '/maintenance/' in path:
        return 'Motorcycles'
    if '/notifications/' in path or '/messages/' in path or '/ratings/' in path or '/sos/' in path:
        return 'Notifications'
    if '/history/' in path:
        return 'History'
    if '/dashboard/' in path or '/analytics/' in path or '/admin/' in path:
        return 'Dashboard'
    if '/health/' in path:
        return 'System'
    return 'System'


def _iter_operations(path_item: Dict) -> Iterable[Tuple[str, Dict]]:
    for method, operation in path_item.items():
        if method.lower() in {'get', 'post', 'put', 'patch', 'delete', 'options', 'head', 'trace'}:
            if isinstance(operation, dict):
                yield method, operation


def cleanup_tags_postprocessing_hook(result: Dict, generator, request, public) -> Dict:
    """Normalize tags and keep only used tags to avoid empty Swagger sections."""
    used_tags = set()

    for path, path_item in result.get('paths', {}).items():
        for _method, operation in _iter_operations(path_item):
            raw_tags = operation.get('tags') or []
            normalized = None

            if raw_tags:
                first = str(raw_tags[0]).strip().lower()
                normalized = _TAG_SYNONYMS.get(first)

            if not normalized:
                normalized = _guess_tag_from_path(path)

            operation['tags'] = [normalized]
            used_tags.add(normalized)

    ordered_tags = [
        {'name': name, 'description': _TAG_DESCRIPTIONS.get(name, '')}
        for name in _TAG_DESCRIPTIONS
        if name in used_tags
    ]

    result['tags'] = ordered_tags
    return result
