select day, campaign_id from {{ ref('stg_campaign_spend') }}
group by day,campaign_id having count(*) > 1
