-- Channel level KPIs. Ratios are computed from sums, never averaged per row.
SELECT
  channel,
  SUM(spend)                                          AS spend,
  SUM(impressions)                                    AS impressions,
  SUM(clicks)                                         AS clicks,
  SUM(conversions)                                    AS conversions,
  SUM(revenue)                                        AS revenue,
  SUM(clicks)::DOUBLE / NULLIF(SUM(impressions), 0)   AS ctr,
  SUM(spend) / NULLIF(SUM(clicks), 0)                 AS cpc,
  SUM(spend) / NULLIF(SUM(conversions), 0)            AS cpa,
  SUM(revenue) / NULLIF(SUM(spend), 0)                AS roas
FROM ads
GROUP BY channel
ORDER BY spend DESC;
