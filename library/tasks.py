from celery import shared_task
from .models import Loan
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from .models import loan
@shared_task
def send_loan_notification(loan_id):
    try:
        loan = Loan.objects.get(id=loan_id)
        member_email = loan.member.user.email
        book_title = loan.book.title
        send_mail(
            subject='Book Loaned Successfully',
            message=f'Hello {loan.member.user.username},\n\nYou have successfully loaned "{book_title}".\nPlease return it by the due date.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[member_email],
            fail_silently=False,
        )
    except Loan.DoesNotExist:
        return
@shared_task
def check_overdue_date():
    """
    Finds all active loans whose due_Date has
    passed
    """

    today = timezone.now().date()

    overdue_loans = (
        Loan.objects
        .select_related('member__user''book')
        .filter(is_returned=False, due_date__lt=today)
    )
    
    for loan in overdue_loans:
        member = loan.member.user
        send_mail(
            subject='Overdue Book reminder',
            message=(
                f'Hello {member.username},\n\n'
                f'Our records show that your loan is overdue'
            ),
            from_email=settingsDEFAULT_FROM_EMAIL,
            recipient_list=[member.email],
            fail_silently=False,
        )