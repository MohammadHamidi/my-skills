import sys
from decimal import Decimal

quantity = int(sys.argv[1])
unit_price = Decimal(sys.argv[2])

revenue = quantity * unit_price

print(f"{revenue:.2f}")