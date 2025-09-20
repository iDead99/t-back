from . models import PushSubscription
from pywebpush import webpush, WebPushException
from django.conf import settings
import json

def send_push_notification(inquiry):
    teacher_user = inquiry.teacher.user

    subscriptions = PushSubscription.objects.filter(user=teacher_user)
    for sub in subscriptions:
        try:
            webpush(
                subscription_info={
                    "endpoint": sub.endpoint,
                    "keys": {
                        "p256dh": sub.p256dh,
                        "auth": sub.auth
                    }
                },
                data=json.dumps({
                    "title": "New Inquiry",
                    "body": f"{inquiry.student_name} just messaged you on TutorLinc"
                }),
                vapid_private_key=settings.VAPID_PRIVATE_KEY,
                vapid_claims={"sub": settings.VAPID_ADMIN_EMAIL}
            )
            print("✅ Push sent successfully")

        except WebPushException as ex:
            print("❌ Push notification failed:", repr(ex))
            if ex.response:
                status_code = ex.response.status_code
                if status_code in [404, 410]:  # 410 = Gone, 404 = Not Found
                    print("🧹 Deleting expired subscription")
                    sub.delete()
                else:
                    try:
                        print("🔎 Response body:", ex.response.json())
                    except Exception:
                        print("🔎 Response (non-JSON):", ex.response.content)