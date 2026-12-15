select * from {{ ref('stg_campaign_spend') }}
where impressions < 0 or clicks < 0 or clicks > impressions or spend_cents < 0
or impressions is null or clicks is null or spend_cents is null
