"""Seed script: creates a demo tenant with signatures, rules, users, and license."""
import asyncio
import uuid
from datetime import UTC, datetime

async def seed():
    from app.db.database import async_session_factory, engine
    from app.db.base import Base
    from app.models import Tenant, Signature, Rule, UserAttribute, License, CustomAttributeDefinition

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session_factory() as db:
        tenant_id = uuid.UUID("11111111-1111-1111-1111-111111111111")

        # Check if already seeded
        existing = await db.get(Tenant, tenant_id)
        if existing:
            print("Demo tenant already exists – skipping.")
            return

        # Tenant
        db.add(Tenant(
            id=tenant_id,
            name="NEXO AI Demo",
            m365_tenant_id="demo-m365-tenant-id",
            subdomain="nexo-demo",
            mode="combo",
            license_count=50,
            status="active",
            onboarded_at=datetime.now(UTC),
        ))

        # Signatures
        sig_extern_id = uuid.UUID("22222222-2222-2222-2222-222222222222")
        db.add(Signature(
            id=sig_extern_id,
            tenant_id=tenant_id,
            name="Extern – Standard",
            html_template=(
                '<table cellpadding="0" cellspacing="0" style="font-family:Arial,sans-serif;font-size:13px;color:#333;">'
                '<tr><td style="padding-bottom:8px;"><strong style="font-size:15px;color:#0f172a;">{{firstName}} {{lastName}}</strong></td></tr>'
                '<tr><td style="color:#64748b;">{{jobTitle}} | {{department}}</td></tr>'
                '<tr><td style="padding-top:8px;border-top:2px solid #60a5fa;">'
                '<strong>{{company}}</strong><br>'
                '{% if phone %}Tel: {{phone}}<br>{% endif %}'
                '{% if mobile %}Mobile: {{mobile}}<br>{% endif %}'
                '{{email}}<br>'
                '{% if city %}{{city}}, {{country}}{% endif %}'
                '</td></tr>'
                '<tr><td style="padding-top:12px;font-size:10px;color:#94a3b8;">'
                'Diese Nachricht ist vertraulich.'
                '</td></tr></table>'
            ),
            created_by="admin@nexo.ch",
        ))

        sig_intern_id = uuid.UUID("33333333-3333-3333-3333-333333333333")
        db.add(Signature(
            id=sig_intern_id,
            tenant_id=tenant_id,
            name="Intern – Minimal",
            html_template=(
                '<table cellpadding="0" cellspacing="0" style="font-family:Arial,sans-serif;font-size:12px;color:#64748b;">'
                '<tr><td><strong style="color:#0f172a;">{{firstName}} {{lastName}}</strong> | {{jobTitle}}</td></tr>'
                '<tr><td>{{phone}} | {{email}}</td></tr></table>'
            ),
            created_by="admin@nexo.ch",
        ))

        sig_campaign_id = uuid.UUID("44444444-4444-4444-4444-444444444444")
        db.add(Signature(
            id=sig_campaign_id,
            tenant_id=tenant_id,
            name="Kampagne – Frühling 2026",
            html_template=(
                '<table cellpadding="0" cellspacing="0" style="font-family:Arial,sans-serif;font-size:13px;color:#333;">'
                '<tr><td style="padding-bottom:8px;"><strong style="font-size:15px;color:#0f172a;">{{firstName}} {{lastName}}</strong></td></tr>'
                '<tr><td style="color:#64748b;">{{jobTitle}} | {{company}}</td></tr>'
                '<tr><td style="padding-top:8px;">{{email}} | {{phone}}</td></tr>'
                '<tr><td style="padding-top:12px;">'
                '<div style="background:linear-gradient(135deg,#3b82f6,#8b5cf6);color:white;padding:12px 16px;border-radius:4px;font-size:12px;">'
                'Fruehlings-Aktion: 20% auf alle Pakete bis 30.04.2026'
                '</div></td></tr></table>'
            ),
            created_by="admin@nexo.ch",
        ))

        # Rules
        db.add(Rule(
            id=uuid.UUID("aaaa1111-1111-1111-1111-111111111111"),
            tenant_id=tenant_id, signature_id=sig_extern_id,
            priority=0, name="Externe Mails – Standard", is_active=True,
            sender_scope="all", recipient_scope="external", mode="both",
        ))
        db.add(Rule(
            id=uuid.UUID("aaaa2222-2222-2222-2222-222222222222"),
            tenant_id=tenant_id, signature_id=sig_intern_id,
            priority=1, name="Interne Mails – Minimal", is_active=True,
            sender_scope="all", recipient_scope="internal", mode="both",
        ))
        db.add(Rule(
            id=uuid.UUID("aaaa3333-3333-3333-3333-333333333333"),
            tenant_id=tenant_id, signature_id=sig_campaign_id,
            priority=0, name="Verkauf – Frühlingskampagne", is_active=False,
            sender_scope="specific", recipient_scope="external", mode="cloud",
            sender_groups=["Verkauf"],
            scheduler_start=datetime(2026, 4, 1, tzinfo=UTC),
            scheduler_end=datetime(2026, 4, 30, 23, 59, tzinfo=UTC),
        ))

        # Users
        users = [
            ("u1", "max.muster@nexo.ch", "Max", "Muster", "CEO", "Geschaeftsleitung", "+41 44 123 45 67", "+41 79 111 22 33"),
            ("u2", "anna.mueller@nexo.ch", "Anna", "Mueller", "CTO", "Engineering", "+41 44 123 45 68", "+41 79 222 33 44"),
            ("u3", "peter.weber@nexo.ch", "Peter", "Weber", "Head of Sales", "Verkauf", "+41 44 123 45 69", "+41 79 333 44 55"),
            ("u4", "sarah.keller@nexo.ch", "Sarah", "Keller", "Product Manager", "Product", "+41 44 123 45 70", None),
            ("u5", "thomas.schmid@nexo.ch", "Thomas", "Schmid", "Senior Engineer", "Engineering", "+41 44 123 45 71", "+41 79 555 66 77"),
            ("u6", "lisa.brunner@nexo.ch", "Lisa", "Brunner", "Marketing Manager", "Marketing", "+41 44 123 45 72", None),
            ("u7", "marco.ferrari@nexo.ch", "Marco", "Ferrari", "Account Executive", "Verkauf", "+41 44 123 45 73", "+41 79 777 88 99"),
        ]
        for uid, email, first, last, title, dept, phone, mobile in users:
            db.add(UserAttribute(
                tenant_id=tenant_id, user_id=uid, email=email,
                display_name=f"{first} {last}", given_name=first, surname=last,
                job_title=title, department=dept, phone=phone, mobile=mobile,
                company="NEXO AI", city="Zuerich", country="Schweiz",
                custom_attrs={"linkedinUrl": f"https://linkedin.com/in/{first.lower()}{last.lower()}"},
                overridden=False, last_synced_at=datetime.now(UTC),
            ))

        # Custom Attributes
        db.add(CustomAttributeDefinition(tenant_id=tenant_id, key="linkedinUrl", label="LinkedIn URL", editable_by_user=True))
        db.add(CustomAttributeDefinition(tenant_id=tenant_id, key="pronouns", label="Pronomen", editable_by_user=True))
        db.add(CustomAttributeDefinition(tenant_id=tenant_id, key="calendlyUrl", label="Calendly Link", editable_by_user=True))

        # License
        db.add(License(
            tenant_id=tenant_id, user_limit=50, used_count=7,
            plan="business", valid_until=datetime(2027, 3, 31, tzinfo=UTC),
        ))

        await db.commit()

    print("=" * 50)
    print("  DEMO TENANT SEEDED SUCCESSFULLY")
    print("=" * 50)
    print(f"  Tenant ID:   11111111-1111-1111-1111-111111111111")
    print(f"  Name:        NEXO AI Demo")
    print(f"  Users:       7")
    print(f"  Signatures:  3 (Extern, Intern, Kampagne)")
    print(f"  Rules:       3 (Extern, Intern, Kampagne)")
    print(f"  License:     Business (7/50, bis 31.03.2027)")
    print(f"  Custom Attrs: linkedinUrl, pronouns, calendlyUrl")
    print()
    print("  Login im Admin UI mit:")
    print("    Tenant ID: 11111111-1111-1111-1111-111111111111")
    print("    Email:     admin@nexo.ch")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(seed())
