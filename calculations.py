# --------------------------------------------------
# ELECTRICITY CALCULATIONS
# --------------------------------------------------


def calculate_daily_units(
    power_watt,
    hours_per_day,
    quantity=1
):
    """
    Calculate daily electricity consumption in kWh.
    """

    units = (
        power_watt
        * hours_per_day
        * quantity
    ) / 1000

    return units


# --------------------------------------------------
# MONTHLY UNITS
# --------------------------------------------------

def calculate_monthly_units(
    power_watt,
    hours_per_day,
    quantity=1,
    days=30
):
    """
    Calculate monthly electricity consumption.
    """

    daily_units = calculate_daily_units(
        power_watt,
        hours_per_day,
        quantity
    )

    return daily_units * days


# --------------------------------------------------
# FLAT BILL
# --------------------------------------------------

def calculate_bill(
    units,
    rate
):
    """
    Calculate bill using a single rate.
    """

    return units * rate


# --------------------------------------------------
# SLAB BILL
# --------------------------------------------------

def calculate_slab_bill(units):
    """
    Calculate estimated electricity bill
    using configurable slabs.

    Demo slabs:

    0 - 100 units   -> ₹5/unit
    101 - 200       -> ₹7/unit
    201 - 300       -> ₹9/unit
    Above 300       -> ₹11/unit
    """

    bill = 0

    # First 100 units
    first_slab = min(units, 100)

    bill += first_slab * 5

    if units <= 100:
        return bill

    # Next 100 units
    second_slab = min(
        units - 100,
        100
    )

    bill += second_slab * 7

    if units <= 200:
        return bill

    # Next 100 units
    third_slab = min(
        units - 200,
        100
    )

    bill += third_slab * 9

    if units <= 300:
        return bill

    # Above 300 units
    remaining_units = units - 300

    bill += remaining_units * 11

    return bill


# --------------------------------------------------
# CONSUMPTION LEVEL
# --------------------------------------------------

def get_consumption_status(units):

    if units < 100:

        return "LOW"

    elif units < 200:

        return "NORMAL"

    elif units < 300:

        return "HIGH"

    else:

        return "VERY HIGH"