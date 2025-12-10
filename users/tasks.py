from django_q.tasks import schedule
from datetime import timedelta
from django.utils.timezone import now
from django.core.mail import send_mail
from .models import TeamMember

def send_reminder_emails():
    pending_members = TeamMember.objects.filter(
        is_active=False,
        joined_date__lte=now() - timedelta(days=7)
    )
    for member in pending_members:
        send_mail(
            subject="Reminder to Join the Team",
            message="You have a pending invitation to join a team.",
            from_email="noreply@yourapp.com",
            recipient_list=[member.user.email]
        )

# Schedule the task
schedule(
    func='your_app.tasks.send_reminder_emails',
    schedule_type='D',
    days=7,  # Run every 7 days
)
