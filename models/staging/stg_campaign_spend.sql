select day, campaign_id, channel, impressions, clicks, spend_cents
from {{ ref('campaign_spend') }}
