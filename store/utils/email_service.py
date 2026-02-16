"""
Email Service Module
Handles sending different types of emails for the e-commerce platform
"""

from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from .models.email import EmailLog
from decimal import Decimal
from datetime import datetime


class EmailService:
    """Service for sending emails"""
    
    FROM_EMAIL = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@ecomm.com')
    
    @staticmethod
    def send_email(recipient_email, recipient_name, subject, email_type, 
                   context=None, order_id=None, user_email=None):
        """
        Send email and log it
        
        Args:
            recipient_email: Email address to send to
            recipient_name: Name of recipient
            subject: Email subject
            email_type: Type of email (for categorization)
            context: Context data for template rendering
            order_id: Optional order ID for reference
            user_email: Optional user email for reference
            
        Returns:
            bool: True if email sent successfully
        """
        try:
            if context is None:
                context = {}
            
            # Add common context
            context['site_name'] = 'Ecomm Store'
            context['current_year'] = datetime.now().year
            
            # Render HTML email template
            template_name = f'emails/{email_type}.html'
            html_message = render_to_string(template_name, context)
            
            # Strip HTML tags for plain text version
            text_message = strip_tags(html_message)
            
            # Create email
            email = EmailMultiAlternatives(
                subject=subject,
                body=text_message,
                from_email=EmailService.FROM_EMAIL,
                to=[recipient_email]
            )
            email.attach_alternative(html_message, "text/html")
            
            # Send email
            email.send(fail_silently=False)
            
            # Log email
            EmailLog.objects.create(
                recipient_email=recipient_email,
                recipient_name=recipient_name,
                subject=subject,
                email_type=email_type,
                body_text=text_message,
                body_html=html_message,
                order_id=order_id,
                user_email=user_email,
                is_sent=True
            )
            
            return True
            
        except Exception as e:
            # Log failed email
            EmailLog.objects.create(
                recipient_email=recipient_email,
                recipient_name=recipient_name,
                subject=subject,
                email_type=email_type,
                body_text='',
                body_html='',
                order_id=order_id,
                user_email=user_email,
                is_sent=False,
                error_message=str(e)
            )
            print(f"Email sending error: {str(e)}")
            return False
    
    @staticmethod
    def send_order_confirmation(customer, orders, totals, payment_method=''):
        """Send order confirmation email"""
        
        context = {
            'customer_name': f"{customer.first_name} {customer.last_name}",
            'customer_email': customer.email,
            'customer_phone': customer.phone,
            'customer_address': customer.address,
            'orders': orders,
            'totals': totals,
            'payment_method': payment_method,
            'order_date': datetime.now().strftime('%d %b %Y, %H:%M'),
        }
        
        return EmailService.send_email(
            recipient_email=customer.email,
            recipient_name=f"{customer.first_name} {customer.last_name}",
            subject=f"Order Confirmation - #{orders[0].id if orders else 'N/A'}",
            email_type='order_confirmation',
            context=context,
            user_email=customer.email
        )
    
    @staticmethod
    def send_payment_receipt(customer, orders, totals, payment_id='', payment_method=''):
        """Send payment receipt"""
        
        context = {
            'customer_name': f"{customer.first_name} {customer.last_name}",
            'customer_email': customer.email,
            'orders': orders,
            'totals': totals,
            'payment_id': payment_id,
            'payment_method': payment_method,
            'payment_date': datetime.now().strftime('%d %b %Y, %H:%M'),
        }
        
        return EmailService.send_email(
            recipient_email=customer.email,
            recipient_name=f"{customer.first_name} {customer.last_name}",
            subject=f"Payment Receipt - #{payment_id}",
            email_type='payment_receipt',
            context=context,
            user_email=customer.email
        )
    
    @staticmethod
    def send_order_status_update(email, name, order_id, status, estimated_delivery=''):
        """Send order status update email"""
        
        status_messages = {
            'Packed': 'Your order has been packed and is ready to ship',
            'On The Way': 'Your order is on its way to you',
            'Delivered': 'Your order has been delivered',
            'Cancel': 'Your order has been cancelled'
        }
        
        context = {
            'customer_name': name,
            'order_id': order_id,
            'status': status,
            'status_message': status_messages.get(status, f'Your order status is: {status}'),
            'estimated_delivery': estimated_delivery,
            'update_date': datetime.now().strftime('%d %b %Y, %H:%M'),
        }
        
        email_type = f'order_{status.lower().replace(" ", "_")}'
        if email_type not in ['order_packed', 'order_on_the_way', 'order_delivered', 'order_cancel']:
            email_type = 'order_packed'
        
        return EmailService.send_email(
            recipient_email=email,
            recipient_name=name,
            subject=f"Order #{order_id} - {status}",
            email_type=email_type,
            context=context,
            order_id=str(order_id),
            user_email=email
        )
    
    @staticmethod
    def send_welcome_email(customer):
        """Send welcome email to new customer"""
        
        context = {
            'customer_name': f"{customer.first_name} {customer.last_name}",
            'customer_email': customer.email,
        }
        
        return EmailService.send_email(
            recipient_email=customer.email,
            recipient_name=f"{customer.first_name} {customer.last_name}",
            subject="Welcome to Ecomm Store!",
            email_type='welcome',
            context=context,
            user_email=customer.email
        )
