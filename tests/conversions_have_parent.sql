select c.* from {{ ref('stg_conversions') }} c
left join {{ ref('stg_campaign_spend') }} s on c.day=s.day and c.campaign_id=s.campaign_id
where s.campaign_id is null or c.revenue_cents is null or c.revenue_cents < 0
