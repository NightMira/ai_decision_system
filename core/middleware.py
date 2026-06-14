# core/middleware.py

import logging

suspicious_logger = logging.getLogger('suspicious')

class SecurityLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        
        # Логируем подозрительные запросы
        suspicious_patterns = [
            '.env', '.git', 'wp-admin', 'phpmyadmin', 
            'adminer', 'config.php', 'backup', '.sql',
            '/etc/passwd', 'cmd.exe', 'union select'
        ]
        
        if any(pattern in request.path.lower() for pattern in suspicious_patterns):
            suspicious_logger.info(
                f'Suspicious request',
                extra={
                    'client_ip': request.META.get('REMOTE_ADDR', 'unknown'),
                    'method': request.method,
                    'path': request.path,
                    'status_code': response.status_code,
                    'size': len(response.content) if hasattr(response, 'content') else 0,
                }
            )
        
        return response