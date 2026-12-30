
# Approved Retail Business Knowledge

```yaml
status: approved

business_glossary:

  - id: retail_customers_m1
    term: Total Number of Customers
    definition: Number of customer records in the customers table.
    synonyms: [Customer Count, Total Customers]
    tables: [retail.customers]
    assumptions: []

  - id: retail_orders_m2_f2
    term: Total Revenue
    definition: Total amount of completed orders in INR, before refund adjustments.
    synonyms: [Total Sales, Completed Order Revenue, Revenue]
    tables: [retail.orders]
    assumptions: []

  - id: retail_orders_m3
    term: Average Order Value
    definition: Average order amount of completed orders in INR.
    synonyms: [AOV, Average Completed Order Amount]
    tables: [retail.orders]
    assumptions: []

  - id: retail_order_items_m2
    term: Total Ordered Units
    definition: Total product quantity across order lines, including all order statuses.
    synonyms: [Total Ordered Quantity]
    tables: [retail.order_items]
    assumptions: []

  - id: retail_order_items_m3
    term: Average Quantity per Order Line
    definition: Average product quantity across individual order lines, including all order statuses.
    synonyms: [Average Line Quantity]
    tables: [retail.order_items]
    assumptions: []

  - id: retail_products_m3
    term: Average Product Price
    definition: Unweighted average catalogue price of all products in INR.
    synonyms: [Mean Catalogue Price, Average Catalogue Price]
    tables: [retail.products]
    assumptions: []

  - id: retail_payments_m2_f1
    term: Total Paid Payments
    definition: Total payment amount in INR for records marked paid.
    synonyms: [Paid Payment Total, Collected Payments]
    tables: [retail.payments]
    assumptions: []

  - id: retail_payments_m3_f1
    term: Average Paid Payment Amount
    definition: Average amount in INR per payment record marked paid.
    synonyms: [Mean Paid Payment Amount]
    tables: [retail.payments]
    assumptions: []

  - id: premium_customer
    term: Premium Customer
    definition: Customer whose current membership tier is Premium.
    synonyms: [Premium Shopper, Premium Member]
    tables: [retail.customers]
    assumptions: []

  - id: completed_order_count
    term: Completed Order Count
    definition: Number of orders whose status is completed.
    synonyms: [Completed Orders, Order Count]
    tables: [retail.orders]
    assumptions: []

  - id: calendar_quarter
    term: Calendar Quarter
    definition: Calendar quarters are Jan-Mar, Apr-Jun, Jul-Sep and Oct-Dec. Last quarter refers to the previous completed calendar quarter. Use orders.created_at with an inclusive start date and exclusive end date.
    synonyms: [Last Quarter, Previous Quarter]
    tables: [retail.orders]
    assumptions: []

  - id: customer_city
    term: Customer City
    definition: Current home city stored in customers.city.
    synonyms: [City, Customer Location]
    tables: [retail.customers]
    assumptions: []


semantic_layer:

  - id: retail_customers_m1
    name: Total Number of Customers
    kind: metric
    table: retail.customers
    column: null
    aggregation: COUNT
    filters: []
    date_column: null
    assumptions: []

  - id: retail_orders_m2_f2
    name: Total Revenue
    kind: metric
    table: retail.orders
    column: amount
    aggregation: SUM
    filters:
      - column: status
        value: completed
    date_column: created_at
    assumptions: []

  - id: retail_orders_m3
    name: Average Order Value
    kind: metric
    table: retail.orders
    column: amount
    aggregation: AVG
    filters:
      - column: status
        value: completed
    date_column: created_at
    assumptions: []

  - id: retail_order_items_m2
    name: Total Ordered Units
    kind: metric
    table: retail.order_items
    column: quantity
    aggregation: SUM
    filters: []
    date_column: null
    assumptions: []

  - id: retail_order_items_m3
    name: Average Quantity per Order Line
    kind: metric
    table: retail.order_items
    column: quantity
    aggregation: AVG
    filters: []
    date_column: null
    assumptions: []

  - id: retail_products_m3
    name: Average Product Price
    kind: metric
    table: retail.products
    column: price
    aggregation: AVG
    filters: []
    date_column: null
    assumptions: []

  - id: retail_payments_m2_f1
    name: Total Paid Payments
    kind: metric
    table: retail.payments
    column: amount
    aggregation: SUM
    filters:
      - column: status
        value: paid
    date_column: null
    assumptions: []

  - id: retail_payments_m3_f1
    name: Average Paid Payment Amount
    kind: metric
    table: retail.payments
    column: amount
    aggregation: AVG
    filters:
      - column: status
        value: paid
    date_column: null
    assumptions: []

  - id: premium_customer
    name: Premium Customer
    kind: filter
    table: retail.customers
    column: null
    aggregation: null
    filters:
      - column: tier
        value: Premium
    date_column: null
    assumptions: []

  - id: completed_order_count
    name: Completed Order Count
    kind: metric
    table: retail.orders
    column: order_id
    aggregation: COUNT
    filters:
      - column: status
        value: completed
    date_column: created_at
    assumptions: []
```
