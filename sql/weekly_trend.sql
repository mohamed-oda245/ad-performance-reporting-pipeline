SELECT
  DATE_TRUNC('week', date)                            AS week,
  channel,
  SUM(spend)                                          AS spend,
  SUM(revenue)                                        AS revenue,
  SUM(revenue) / NULLIF(SUM(spend), 0)                AS roas,
  SUM(spend) / NULLIF(SUM(conversions), 0)            AS cpa
FROM ads
GROUP BY 1, 2
ORDER BY 1, 2;
