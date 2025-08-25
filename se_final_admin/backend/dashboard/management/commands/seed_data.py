from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from random import randint, choice
from decimal import Decimal

from dashboard.models import Contributor, WalletDeposit, ContentFlag

User = get_user_model()


class Command(BaseCommand):
    help = "Seed dummy admin, users, contributors, wallet deposits, content flags, and pending creators for validation."

    def handle(self, *args, **kwargs):
        # --- Admin (login for dashboard) ---
        admin, _ = User.objects.get_or_create(
            email="admin@example.com",
            defaults={"username": "admin", "role": "ADMIN"},
        )
        if not admin.has_usable_password():
            admin.set_password("Admin@123")
            admin.is_staff = True  # ensure admin site access
            admin.save()

        # --- Users ---
        users = []
        for i in range(12):
            email = f"user{i+1}@example.com"
            u, _ = User.objects.get_or_create(
                email=email,
                defaults={"username": f"user{i+1}", "role": "USER"},
            )
            if not u.has_usable_password():
                u.set_password("Password@123")
                u.save()
            users.append(u)

        # --- Base contributors (first 5 users) ---
        # If you're using the new Contributor fields, set display_name/avatar/status sensibly.
        for u in users[:5]:
            display_name = (u.username or u.email.split("@")[0]).title()
            Contributor.objects.update_or_create(
                user=u,
                defaults={
                    "display_name": display_name,
                    "avatar_url": f"https://i.pravatar.cc/80?u={u.email}",
                    # mark some as already approved so the pending tab shows only pending ones we add below
                    "status": Contributor.Status.APPROVED,
                    "approved_at": timezone.now(),
                    "approved_by": admin,
                    "rejected_at": None,
                    "rejection_reason": "",
                },
            )

        # --- Explicit pending creators for the "Creator Validation" tab ---
        # 1) Ahsan (PENDING)
        ahsan, _ = User.objects.get_or_create(
            email="ahsan@example.com",
            defaults={"username": "Ahsan", "role": "USER"},
        )
        if not ahsan.has_usable_password():
            ahsan.set_password("Password@123")
            ahsan.save()

        Contributor.objects.update_or_create(
            user=ahsan,
            defaults={
                "display_name": "Ahsan Shahid",
                "avatar_url": "https://i.pravatar.cc/80?img=12",
                "status": Contributor.Status.PENDING,
                "approved_at": None,
                "approved_by": None,
                "rejected_at": None,
                "rejection_reason": "",
            },
        )

        # 2) Mehak (PENDING)
        mehak, _ = User.objects.get_or_create(
            email="mehak@example.com",
            defaults={"username": "Mehak", "role": "USER"},
        )
        if not mehak.has_usable_password():
            mehak.set_password("Password@123")
            mehak.save()

        Contributor.objects.update_or_create(
            user=mehak,
            defaults={
                "display_name": "Mehak Zulfiqar",
                "avatar_url": "https://i.pravatar.cc/80?img=32",
                "status": Contributor.Status.PENDING,
                "approved_at": None,
                "approved_by": None,
                "rejected_at": None,
                "rejection_reason": "",
            },
        )

        # Optionally add one REJECTED example for completeness (not required by UI)
        rejected_user, _ = User.objects.get_or_create(
            email="rejected@example.com",
            defaults={"username": "RejectedUser", "role": "USER"},
        )
        if not rejected_user.has_usable_password():
            rejected_user.set_password("Password@123")
            rejected_user.save()

        Contributor.objects.update_or_create(
            user=rejected_user,
            defaults={
                "display_name": "Rejected Creator",
                "avatar_url": "https://i.pravatar.cc/80?img=8",
                "status": Contributor.Status.REJECTED,
                "approved_at": None,
                "approved_by": None,
                "rejected_at": timezone.now(),
                "rejection_reason": "Incomplete verification documents",
            },
        )

        # --- Wallet deposits (random, idempotent-ish) ---
        # Clear and re-create for a predictable demo each run.
        WalletDeposit.objects.all().delete()
        total = Decimal(0)
        deposit_users = users + [ahsan, mehak]
        for u in deposit_users:
            # 1–3 deposits per user
            for _ in range(randint(1, 3)):
                amt = Decimal(randint(50, 150))
                WalletDeposit.objects.create(user=u, amount=amt)
                total += amt

        # --- Content flags (random, idempotent-ish) ---
        ContentFlag.objects.all().delete()
        for _ in range(7):
            ContentFlag.objects.create(
                user=choice(deposit_users),
                reason=choice(
                    [
                        "Spam",
                        "Plagiarism",
                        "Inappropriate content",
                        "Test",
                        "Copyright concern",
                    ]
                ),
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Seed complete: admin, users, contributors (approved/pending/rejected), "
                f"wallet deposits (total ~{total}), and content flags."
            )
        )
