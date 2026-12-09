def migrate(cr, version):
    """Preserve rates on pre-existing confirmed, completed or cancelled rentals."""
    cr.execute("""
        UPDATE bike_rental
           SET agreed_daily_price = COALESCE(daily_price, 0),
               agreed_weekly_price = COALESCE(weekly_price, 0),
               agreed_monthly_price = COALESCE(monthly_price, 0),
               pricing_frozen = TRUE
         WHERE state != 'draft' AND NOT COALESCE(pricing_frozen, FALSE)
    """)
