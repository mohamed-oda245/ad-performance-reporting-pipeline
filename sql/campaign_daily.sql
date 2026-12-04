SELECT date, channel, campaign, spend, clicks, conversions, revenue,
       spend / NULLIF(conversions, 0) AS cpa,
       spend / NULLIF(clicks, 0)      AS cpc
FROM ads
ORDER BY campaign, date;
