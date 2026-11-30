from datetime import datetime, timedelta

AT_RISK_WINDOW = timedelta(hours=2)
STUCK_THRESHOLD = timedelta(hours=24)

WEIGHT_ENQUIRY = 100
WEIGHT_DELAYED = 80
WEIGHT_STUCK = 60
WEIGHT_AT_RISK = 40