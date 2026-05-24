# Celesta Glow - Anti-Aging Skincare E-commerce

## Problem Statement
Build this repo: https://github.com/shadnazar/ecom1.git (reference live: prelauch.celestaglow.com)

## Architecture
- **Backend**: FastAPI + MongoDB (Motor) — /app/backend
- **Frontend**: React 19 + CRACO + Tailwind + shadcn/ui — /app/frontend
- **Integrations**: Razorpay (payments), SendGrid/Gmail SMTP (email), Cloudinary (images), Delhivery (logistics), WhatsApp Business API, Emergent LLM (AI blog/skin analysis)

## What's Implemented (2026-02 — repo clone build)
- Full e-commerce: products, combos, cart, checkout, COD + Razorpay
- Admin panel: orders, products with shades, reviews moderation, analytics, blog AI
- Employee panel with permissions
- Skin analysis (AI), Routine builder, Consultation flow
- Referral system, Coupons, Reviews
- Niche pages: Anti-Aging, Skincare, Cosmetics
- Location pages, SEO blogs
- 30+ admin/customer routes, push/in-site notifications

## Status
- Backend RUNNING on :8001 (all migrations + seeds applied)
- Frontend RUNNING on :3000 (200 OK, full UI rendering)
- MongoDB seeded: 5 products, 3 combos, 22 sample products, niches, coupons (WELCOME50, MAY26, MAYGLOW, JUNEARLY)

## Optional Env Vars (not configured — features degrade gracefully)
RAZORPAY_KEY_ID/SECRET, SMTP_*, SENDGRID_API_KEY, CLOUDINARY_*, DELHIVERY_API_KEY, WHATSAPP_*, EMERGENT_LLM_KEY, ADMIN_PASSWORD (default: celestaglow2024)

## Next Action Items
- Provide API keys to enable: Razorpay payments, email notifications, Cloudinary uploads, Delhivery shipping, AI blog/skin analysis
- Configure ADMIN_PASSWORD (currently default)
