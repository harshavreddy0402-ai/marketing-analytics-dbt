select conversion_id, day, campaign_id, revenue_cents
from {{ ref('conversions') }}
