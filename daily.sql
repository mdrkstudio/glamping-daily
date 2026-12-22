WITH first_payment AS (
    SELECT booking, min(at) AS paid_at
    FROM payments
    GROUP BY booking
),
sales AS (
    SELECT b.id, b.nights
    FROM bookings b
    JOIN leads l ON l.source = b.source AND l.id = b.lead
    JOIN first_payment p ON p.booking = b.id
    LEFT JOIN cancellations c ON c.booking = b.id
    WHERE substr(p.paid_at, 1, 10) = :day
      AND (c.at IS NULL OR c.at > p.paid_at)
)
SELECT (SELECT count(*) FROM leads WHERE substr(at, 1, 10) = :day) AS leads,
       count(*) AS first_payments,
       coalesce(sum(nights), 0) AS sold_nights
FROM sales;
