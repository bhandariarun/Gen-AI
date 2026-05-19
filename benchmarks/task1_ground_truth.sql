-- Task 1 ground-truth SQL benchmark queries.
-- All queries are read-only and written for PostgreSQL using the quoted column names from seed.sql.

-- 001. List all products
SELECT *
FROM products;

-- 002. Get all customers
SELECT *
FROM customers;

-- 003. Show all orders
SELECT *
FROM orders;

-- 004. List all employees
SELECT *
FROM employees;

-- 005. Get all offices
SELECT *
FROM offices;

-- 006. Show all product lines
SELECT *
FROM productlines;

-- 007. List all payments
SELECT *
FROM payments;

-- 008. Get product names and prices
SELECT "productName", "buyPrice", "MSRP"
FROM products;

-- 009. Get customer names and cities
SELECT "customerName", "city"
FROM customers;

-- 010. List employee first and last names
SELECT "firstName", "lastName"
FROM employees;

-- 011. Get all order dates
SELECT "orderDate"
FROM orders;

-- 012. Show product vendor list
SELECT DISTINCT "productVendor"
FROM products;

-- 013. Get all product codes
SELECT "productCode"
FROM products;

-- 014. List all countries from offices
SELECT DISTINCT "country"
FROM offices;

-- 015. Show all order statuses
SELECT DISTINCT "status"
FROM orders;

-- 016. Get all payment amounts
SELECT "amount"
FROM payments;

-- 017. List all job titles
SELECT DISTINCT "jobTitle"
FROM employees;

-- 018. Get customer phone numbers
SELECT "customerName", "phone"
FROM customers;

-- 019. Show product MSRP values
SELECT "productName", "MSRP"
FROM products;

-- 020. List order numbers
SELECT "orderNumber"
FROM orders;

-- 021. Get orders with customer names
SELECT o."orderNumber", o."orderDate", o."status", c."customerName"
FROM orders AS o
JOIN customers AS c ON o."customerNumber" = c."customerNumber";

-- 022. Get employees with office city
SELECT e."employeeNumber", e."firstName", e."lastName", o."city"
FROM employees AS e
JOIN offices AS o ON e."officeCode" = o."officeCode";

-- 023. Get payments with customer names
SELECT p."checkNumber", p."paymentDate", p."amount", c."customerName"
FROM payments AS p
JOIN customers AS c ON p."customerNumber" = c."customerNumber";

-- 024. Get order details with product names
SELECT od."orderNumber", od."productCode", p."productName", od."quantityOrdered", od."priceEach"
FROM orderdetails AS od
JOIN products AS p ON od."productCode" = p."productCode";

-- 025. Get products with product line description
SELECT p."productCode", p."productName", p."productLine", pl."textDescription"
FROM products AS p
JOIN productlines AS pl ON p."productLine" = pl."productLine";

-- 026. Get customers with sales rep names
SELECT c."customerNumber", c."customerName", e."firstName" AS "salesRepFirstName", e."lastName" AS "salesRepLastName"
FROM customers AS c
LEFT JOIN employees AS e ON c."salesRepEmployeeNumber" = e."employeeNumber";

-- 027. Get orders with customer city
SELECT o."orderNumber", o."orderDate", o."status", c."city"
FROM orders AS o
JOIN customers AS c ON o."customerNumber" = c."customerNumber";

-- 028. Get employees and their manager
SELECT e."employeeNumber", e."firstName", e."lastName", m."firstName" AS "managerFirstName", m."lastName" AS "managerLastName"
FROM employees AS e
LEFT JOIN employees AS m ON e."reportsTo" = m."employeeNumber";

-- 029. Get orderdetails with product vendor
SELECT od."orderNumber", od."productCode", p."productVendor", od."quantityOrdered", od."priceEach"
FROM orderdetails AS od
JOIN products AS p ON od."productCode" = p."productCode";

-- 030. Get payments with customer country
SELECT p."checkNumber", p."paymentDate", p."amount", c."country"
FROM payments AS p
JOIN customers AS c ON p."customerNumber" = c."customerNumber";

-- 031. Count customers per country
SELECT "country", COUNT(*) AS "customerCount"
FROM customers
GROUP BY "country"
ORDER BY "country";

-- 032. Total payments per customer
SELECT c."customerNumber", c."customerName", SUM(p."amount") AS "totalPayments"
FROM customers AS c
JOIN payments AS p ON c."customerNumber" = p."customerNumber"
GROUP BY c."customerNumber", c."customerName"
ORDER BY c."customerNumber";

-- 033. Number of orders per status
SELECT "status", COUNT(*) AS "orderCount"
FROM orders
GROUP BY "status"
ORDER BY "status";

-- 034. Products per product line
SELECT "productLine", COUNT(*) AS "productCount"
FROM products
GROUP BY "productLine"
ORDER BY "productLine";

-- 035. Employees per office
SELECT o."officeCode", o."city", COUNT(e."employeeNumber") AS "employeeCount"
FROM offices AS o
LEFT JOIN employees AS e ON o."officeCode" = e."officeCode"
GROUP BY o."officeCode", o."city"
ORDER BY o."officeCode";

-- 036. Total stock per product vendor
SELECT "productVendor", SUM("quantityInStock") AS "totalStock"
FROM products
GROUP BY "productVendor"
ORDER BY "productVendor";

-- 037. Average buy price per product line
SELECT "productLine", AVG("buyPrice") AS "averageBuyPrice"
FROM products
GROUP BY "productLine"
ORDER BY "productLine";

-- 038. Orders per customer
SELECT c."customerNumber", c."customerName", COUNT(o."orderNumber") AS "orderCount"
FROM customers AS c
LEFT JOIN orders AS o ON c."customerNumber" = o."customerNumber"
GROUP BY c."customerNumber", c."customerName"
ORDER BY c."customerNumber";

-- 039. Max MSRP per product line
SELECT "productLine", MAX("MSRP") AS "maxMSRP"
FROM products
GROUP BY "productLine"
ORDER BY "productLine";

-- 040. Min buy price per vendor
SELECT "productVendor", MIN("buyPrice") AS "minBuyPrice"
FROM products
GROUP BY "productVendor"
ORDER BY "productVendor";

-- 041. Total number of customers
SELECT COUNT(*) AS "totalCustomers"
FROM customers;

-- 042. Total number of products
SELECT COUNT(*) AS "totalProducts"
FROM products;

-- 043. Total revenue from payments
SELECT SUM("amount") AS "totalRevenue"
FROM payments;

-- 044. Average product price
SELECT AVG("buyPrice") AS "averageProductPrice"
FROM products;

-- 045. Max payment amount
SELECT MAX("amount") AS "maxPaymentAmount"
FROM payments;

-- 046. Min payment amount
SELECT MIN("amount") AS "minPaymentAmount"
FROM payments;

-- 047. Count total orders
SELECT COUNT(*) AS "totalOrders"
FROM orders;

-- 048. Total quantity in stock
SELECT SUM("quantityInStock") AS "totalQuantityInStock"
FROM products;

-- 049. Average MSRP
SELECT AVG("MSRP") AS "averageMSRP"
FROM products;

-- 050. Number of employees
SELECT COUNT(*) AS "numberOfEmployees"
FROM employees;
