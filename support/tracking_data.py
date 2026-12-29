DELIVERY_DATA = {
    # Order 1, FedEx, dispatched to Boston. Still late, which matches the open refund.
    "FD99281733": {
        "status": "In Transit",
        "last_location": "FedEx Newark Hub",
        "last_update": "2 days ago",
        "estimated_delivery": "Tomorrow",
        "delay_reason": "High volume at sorting facility",
    },
    # Order 2, UPS, delivered to Boston.
    "UP44729103": {
        "status": "Delivered",
        "last_location": "Delivered to 14 Beacon Street, Boston, MA 02108",
        "last_update": "On time",
        "estimated_delivery": "Delivered",
        "delay_reason": None,
    },
    # Order 3, UPS, delivered to Boston.
    "UP88103742": {
        "status": "Delivered",
        "last_location": "Delivered to 14 Beacon Street, Boston, MA 02108",
        "last_update": "On time",
        "estimated_delivery": "Delivered",
        "delay_reason": None,
    },
    # Order 6, FedEx, dispatched to New York.
    "FD556612309": {
        "status": "In Transit",
        "last_location": "FedEx New York Metro Hub",
        "last_update": "1 day ago",
        "estimated_delivery": "2 days",
        "delay_reason": None,
    },
    # Order 7, UPS, delivered to Seattle.
    "UP77412390": {
        "status": "Delivered",
        "last_location": "Delivered to 915 Pine Street, Seattle, WA 98101",
        "last_update": "On time",
        "estimated_delivery": "Delivered",
        "delay_reason": None,
    },
    # Order 8, FedEx, delivered to Seattle.
    "FD33219876": {
        "status": "Delivered",
        "last_location": "Delivered to 915 Pine Street, Seattle, WA 98101",
        "last_update": "On time",
        "estimated_delivery": "Delivered",
        "delay_reason": None,
    },
    # Order 9, FedEx, dispatched to Seattle.
    "FD10293847": {
        "status": "In Transit",
        "last_location": "FedEx Seattle Sort Facility",
        "last_update": "3 hours ago",
        "estimated_delivery": "Today",
        "delay_reason": None,
    },
    # Fraud test user orders 11-15, all delivered to Philadelphia.
    "FD11111111": {
        "status": "Delivered",
        "last_location": "Delivered to 22 Market Street, Philadelphia, PA 19107",
        "last_update": "On time",
        "estimated_delivery": "Delivered",
        "delay_reason": None,
    },
    "UP22222222": {
        "status": "Delivered",
        "last_location": "Delivered to 22 Market Street, Philadelphia, PA 19107",
        "last_update": "On time",
        "estimated_delivery": "Delivered",
        "delay_reason": None,
    },
    "FD33333333": {
        "status": "Delivered",
        "last_location": "Delivered to 22 Market Street, Philadelphia, PA 19107",
        "last_update": "On time",
        "estimated_delivery": "Delivered",
        "delay_reason": None,
    },
    "UP44444444": {
        "status": "Delivered",
        "last_location": "Delivered to 22 Market Street, Philadelphia, PA 19107",
        "last_update": "On time",
        "estimated_delivery": "Delivered",
        "delay_reason": None,
    },
    "FD55555555": {
        "status": "Delivered",
        "last_location": "Delivered to 22 Market Street, Philadelphia, PA 19107",
        "last_update": "On time",
        "estimated_delivery": "Delivered",
        "delay_reason": None,
    },
}
