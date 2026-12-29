
-- 1. Find the top 5 vendors based on total payment amount
SELECT
    v.vendor_id,
    v.vendor_name,
    SUM(p.amount) AS total_amount
FROM vendors v
JOIN vendor_payments p ON v.vendor_id = p.vendor_id
GROUP BY v.vendor_id, v.vendor_name
ORDER BY total_amount DESC
LIMIT 5;


-- 2. Find duplicate invoice numbers
SELECT
    invoice_number,
    COUNT(*) AS duplicate_count
FROM vendor_payments
GROUP BY invoice_number
HAVING COUNT(*) > 1;


-- 3. Calculate total payment amount for each month
SELECT
    TO_CHAR(invoice_date, 'YYYY-MM') AS month,
    SUM(amount) AS monthly_total
FROM vendor_payments
GROUP BY TO_CHAR(invoice_date, 'YYYY-MM')
ORDER BY month;


-- 4. Find late payments (payments made after the due date)
SELECT
    invoice_id,
    invoice_number,
    vendor_name,
    due_date,
    payment_date
FROM vendor_payments
WHERE payment_date > due_date;


-- 5. Find the total invoice amount for each department
SELECT
    department,
    SUM(amount) AS total_amount
FROM vendor_payments
GROUP BY department
ORDER BY total_amount DESC;


-- 6. Count invoices based on payment status
SELECT
    status,
    COUNT(*) AS invoice_count
FROM vendor_payments
GROUP BY status
ORDER BY invoice_count DESC;


-- 7. Find the average invoice amount for each vendor
SELECT
    vendor_name,
    ROUND(AVG(amount), 2) AS average_amount
FROM vendor_payments
GROUP BY vendor_name
ORDER BY average_amount DESC;


-- 8. Find vendors whose total invoice amount exceeds 100000
SELECT
    vendor_id,
    vendor_name,
    SUM(amount) AS total_amount
FROM vendor_payments
GROUP BY vendor_id, vendor_name
HAVING SUM(amount) > 100000
ORDER BY total_amount DESC;


-- 9. Rank vendors based on their total invoice amount
SELECT
    vendor_name,
    SUM(amount) AS total_amount,
    RANK() OVER (ORDER BY SUM(amount) DESC) AS vendor_rank
FROM vendor_payments
GROUP BY vendor_name;


-- 10. Find unpaid invoices with vendor details
SELECT
    v.vendor_id,
    v.vendor_name,
    p.invoice_number,
    p.amount,
    p.status
FROM vendors v
JOIN vendor_payments p ON v.vendor_id = p.vendor_id
WHERE p.status IN ('Pending', 'Overdue')
ORDER BY p.amount DESC;
