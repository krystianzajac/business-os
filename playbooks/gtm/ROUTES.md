# Routes

Template: ROUTES v1

## Rules for every route

Every route inherits [CORE_RULES.md](CORE_RULES.md), the gates in [MASTER_PLAYBOOK.md](MASTER_PLAYBOOK.md), the approval and autonomy rules in [OPERATIONS/AUTHORITY.md](OPERATIONS/AUTHORITY.md), the task and side-effect protocol in [OPERATIONS/WORK_ENGINE.md](OPERATIONS/WORK_ENGINE.md), and the controls in [SECURITY/DATA_AND_CHANNELS.md](SECURITY/DATA_AND_CHANNELS.md) and [SECURITY/CLAIMS_AND_BRAND.md](SECURITY/CLAIMS_AND_BRAND.md). A route repeats none of them. Every route starts in SHADOW (autonomy level L0: simulate and draft, no live side effects) and moves up only as [OPERATIONS/DEPLOYMENT_RUNBOOK.md](OPERATIONS/DEPLOYMENT_RUNBOOK.md) says, or for the work an approved [start sheet](FORMS/START_SHEET.md) names. A route's own stops and approvals are added to these, never taken from them.

## Route index

| ID | Route | Owner | Starting mode | Recipes | Forms |
|---|---|---|---|---|---|
| GTM-01 | [Cross-channel campaign orchestration](ROUTES/campaign-launch.md) | [lead](AGENTS/lead.md) | SHADOW | [brief-and-scope](../../recipes/brief-and-scope/RECIPE.md), [kpi-dashboard-and-review](../../recipes/kpi-dashboard-and-review/RECIPE.md) | [CAMPAIGN_BRIEF](FORMS/CAMPAIGN_BRIEF.md), [RECORDS](FORMS/RECORDS.md) |
| GTM-02 | [Creative, video and educational assets](ROUTES/creative-video.md) | [creative](AGENTS/creative.md) | SHADOW | [render-brand-graphics-from-html](../../recipes/render-brand-graphics-from-html/RECIPE.md) | [RECORDS](FORMS/RECORDS.md) |
| GTM-03 | [E-commerce merchandising and conversion](ROUTES/ecommerce-cro.md) | [growth-experiments](AGENTS/growth-experiments.md) | SHADOW | none | [RECORDS](FORMS/RECORDS.md) |
| GTM-04 | [Experiment design and analysis](ROUTES/experiment.md) | [growth-experiments](AGENTS/growth-experiments.md) | SHADOW | none | [RECORDS](FORMS/RECORDS.md) |
| GTM-05 | [Market research and stakeholder mapping](ROUTES/market-research.md) | [research-strategy](AGENTS/research-strategy.md) | SHADOW | none | [RECORDS](FORMS/RECORDS.md) |
| GTM-06 | [Meetings, inbound, follow-up and handover](ROUTES/meetings-handover.md) | [sales](AGENTS/sales.md) | SHADOW | [book-a-meeting](../../recipes/book-a-meeting/RECIPE.md), [choose-follow-up-route](../../recipes/choose-follow-up-route/RECIPE.md), [shared-enquiry-triage](../../recipes/shared-enquiry-triage/RECIPE.md), [verify-contact-and-pipeline-history](../../recipes/verify-contact-and-pipeline-history/RECIPE.md) | [RECORDS](FORMS/RECORDS.md) |
| GTM-07 | [Newsletter, nurture and lifecycle](ROUTES/newsletter-lifecycle.md) | [lifecycle](AGENTS/lifecycle.md) | SHADOW | none | [RECORDS](FORMS/RECORDS.md) |
| GTM-08 | [Organic content, social and community](ROUTES/organic-social.md) | [channel-community](AGENTS/channel-community.md) | SHADOW | [ask-for-public-reviews](../../recipes/ask-for-public-reviews/RECIPE.md), [public-review-monitoring-and-reply](../../recipes/public-review-monitoring-and-reply/RECIPE.md) | [RECORDS](FORMS/RECORDS.md) |
| GTM-09 | [Outbound sales, email and direct messages](ROUTES/outbound.md) | [sales](AGENTS/sales.md) | SHADOW | [cold-email-send-watch-and-resume](../../recipes/cold-email-send-watch-and-resume/RECIPE.md), [verify-contact-and-pipeline-history](../../recipes/verify-contact-and-pipeline-history/RECIPE.md) | [OUTBOUND_SEQUENCES](FORMS/OUTBOUND_SEQUENCES.md), [RECORDS](FORMS/RECORDS.md) |
| GTM-10 | [Paid campaign and pacing](ROUTES/paid-campaign.md) | [paid-media](AGENTS/paid-media.md) | SHADOW | [offer-and-landing-page](../../recipes/offer-and-landing-page/RECIPE.md) | [SEO_AND_AI_SEARCH_BRIEF](FORMS/SEO_AND_AI_SEARCH_BRIEF.md), [RECORDS](FORMS/RECORDS.md) |
| GTM-11 | [Partnerships, referral and co-marketing](ROUTES/partner.md) | [partnerships](AGENTS/partnerships.md) | SHADOW | none | [PARTNER_PROGRAMME](FORMS/PARTNER_PROGRAMME.md), [RECORDS](FORMS/RECORDS.md) |
| GTM-12 | [Positioning, offer and GTM planning](ROUTES/positioning-offer.md) | [research-strategy](AGENTS/research-strategy.md) | SHADOW | [buyer-lens-check](../../recipes/buyer-lens-check/RECIPE.md) | [GTM_PLAN_ONE_PAGE](FORMS/GTM_PLAN_ONE_PAGE.md), [RECORDS](FORMS/RECORDS.md) |
| GTM-13 | [Product-led growth and activation](ROUTES/product-led.md) | [lifecycle](AGENTS/lifecycle.md) | SHADOW | none | [RECORDS](FORMS/RECORDS.md) |
| GTM-14 | [Retention, expansion and customer advocacy](ROUTES/retention-expansion.md) | [lifecycle](AGENTS/lifecycle.md) | SHADOW | none | [RECORDS](FORMS/RECORDS.md) |
| GTM-15 | [Website, SEO, AI search and conversion](ROUTES/website-search.md) | [web-search](AGENTS/web-search.md) | SHADOW | [edit-cms-draft-safely](../../recipes/edit-cms-draft-safely/RECIPE.md), [ai-ready-website](../../recipes/ai-ready-website/RECIPE.md) | [RECORDS](FORMS/RECORDS.md) |

## Routes

Each route is its own page, in [ROUTES/](ROUTES/campaign-launch.md): trigger and inputs, specific execution steps, acceptance criteria, what stops it, what needs a person and the next owner. The page of the route is the route; this index only lists it. The routes with live consequences also use the checks in [VALIDATION/check_preflight.py](VALIDATION/check_preflight.py), listed in [OPERATIONS/ROUTE_ADDITIONS.md](OPERATIONS/ROUTE_ADDITIONS.md).
