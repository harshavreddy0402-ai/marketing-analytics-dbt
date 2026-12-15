select channel, sum(impressions) as impressions, sum(clicks) as clicks,
       sum(spend_cents) as spend_cents, sum(conversions) as conversions,
       sum(revenue_cents) as revenue_cents,
       1.0*sum(clicks)/nullif(sum(impressions),0) as ctr,
       1.0*sum(conversions)/nullif(sum(clicks),0) as conversion_rate,
       1.0*sum(spend_cents)/nullif(sum(conversions),0)/100.0 as cpa_usd,
       1.0*sum(revenue_cents)/nullif(sum(spend_cents),0) as roas
from {{ ref('fct_campaign_daily') }}
group by channel
