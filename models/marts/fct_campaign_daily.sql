with converted as (
    select day, campaign_id, count(*) as conversions, sum(revenue_cents) as revenue_cents
    from {{ ref('stg_conversions') }}
    group by day, campaign_id
)
select s.day, s.campaign_id, s.channel, s.impressions, s.clicks, s.spend_cents,
       coalesce(c.conversions,0) as conversions, coalesce(c.revenue_cents,0) as revenue_cents
from {{ ref('stg_campaign_spend') }} s
left join converted c on s.day=c.day and s.campaign_id=c.campaign_id
